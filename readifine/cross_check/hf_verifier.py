"""Đối chiếu nhận định bằng model mã nguồn mở: bge-m3 → bge-reranker-v2-m3 → NLI."""

from collections.abc import Callable
from functools import lru_cache
from typing import Any, Literal

from readifine.config import get_settings
from readifine.schemas import Claim, ClaimVerdict, VerdictType

EMBEDDING_MODEL = "BAAI/bge-m3"
RERANKER_MODEL = "BAAI/bge-reranker-v2-m3"

# Số ứng viên bge-m3 giữ lại cho reranker, tính theo bội số của top_k.
RECALL_FACTOR = 4
# Xác suất tối thiểu để một đoạn văn được coi là xác nhận / bác bỏ nhận định.
DECISION_THRESHOLD = 0.5

NliLabel = Literal["supported", "refuted", "nei"]

_LABEL_ALIASES: dict[str, NliLabel] = {
    "entailment": "supported",
    "supported": "supported",
    "contradiction": "refuted",
    "refuted": "refuted",
    "neutral": "nei",
    "nei": "nei",
}


def to_canonical_label(raw: str) -> NliLabel:
    """Đổi tên nhãn của model (entailment/neutral/...) sang nhãn trong Data Contract."""
    label = _LABEL_ALIASES.get(raw.strip().lower())
    if label is None:
        raise ValueError(
            f"Nhãn NLI không nhận diện được: {raw!r}. "
            f"Kiểm tra `id2label` của model, cần một trong {sorted(_LABEL_ALIASES)}."
        )
    return label


@lru_cache(maxsize=1)
def _load_embedder() -> Any:
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL)


@lru_cache(maxsize=1)
def _load_reranker() -> Any:
    from sentence_transformers import CrossEncoder

    return CrossEncoder(RERANKER_MODEL)


@lru_cache(maxsize=1)
def _load_nli() -> Any:
    from transformers import pipeline

    return pipeline("text-classification", model=get_settings().nli_model, top_k=None)


def _silent(_message: str) -> None:
    """Mặc định khi nơi gọi không cần theo dõi tiến độ."""


def _rank_passages(
    claims: list[str],
    passages: list[str],
    top_k: int,
    on_step: Callable[[str], None] = _silent,
) -> list[list[str]]:
    """Với mỗi nhận định, trả về tối đa `top_k` đoạn liên quan nhất (tốt nhất đứng đầu)."""
    on_step("Đang tìm đoạn gần nghĩa bằng bge-m3 (lần đầu cần nạp mô hình)...")
    embedder = _load_embedder()
    passage_vectors = embedder.encode(passages, normalize_embeddings=True)
    claim_vectors = embedder.encode(claims, normalize_embeddings=True)
    # Vector đã chuẩn hoá nên tích vô hướng chính là cosine similarity.
    similarities = claim_vectors @ passage_vectors.T

    on_step("Đang chuẩn bị bge-reranker-v2-m3...")
    reranker = _load_reranker()
    ranked: list[list[str]] = []
    for number, (claim, row) in enumerate(zip(claims, similarities, strict=True), start=1):
        on_step(f"Đang xếp hạng bằng chứng cho nhận định {number}/{len(claims)}...")
        order = sorted(range(len(passages)), key=lambda i: float(row[i]), reverse=True)
        candidates = [passages[i] for i in order[: top_k * RECALL_FACTOR]]
        scores = reranker.predict([(claim, passage) for passage in candidates])
        best = sorted(range(len(candidates)), key=lambda i: float(scores[i]), reverse=True)
        ranked.append([candidates[i] for i in best[:top_k]])
    return ranked


def _classify(claim: str, passages: list[str]) -> list[dict[NliLabel, float]]:
    """Chạy NLI (premise = đoạn văn, hypothesis = nhận định) cho từng đoạn."""
    inputs = [{"text": passage, "text_pair": claim} for passage in passages]
    outputs = _load_nli()(inputs, truncation=True, max_length=512)
    return [
        {to_canonical_label(item["label"]): float(item["score"]) for item in output}
        for output in outputs
    ]


def _decide_verdict(scores: list[dict[NliLabel, float]]) -> tuple[VerdictType, int]:
    """Gộp kết quả NLI của nhiều đoạn thành một phán định.

    `scores` xếp theo thứ tự reranker (liên quan nhất trước). Trả về phán định và chỉ số
    đoạn dùng làm bằng chứng. Tín hiệu mạnh nhất (xác nhận hoặc bác bỏ) thắng; nếu không
    tín hiệu nào đạt `DECISION_THRESHOLD` thì coi là nguồn không đề cập.
    """
    support = max(range(len(scores)), key=lambda i: scores[i].get("supported", 0.0))
    refute = max(range(len(scores)), key=lambda i: scores[i].get("refuted", 0.0))
    support_score = scores[support].get("supported", 0.0)
    refute_score = scores[refute].get("refuted", 0.0)

    if max(support_score, refute_score) < DECISION_THRESHOLD:
        return "not_mentioned", 0
    if refute_score > support_score:
        return "contradicted", refute
    return "supported", support


def verify_claims_hf(
    claims: list[Claim],
    passages: list[str],
    top_k: int = 3,
    on_step: Callable[[str], None] | None = None,
) -> list[ClaimVerdict]:
    """Phán định từng nhận định dựa trên các đoạn văn nguồn, không cần Gemini.

    `passages` nên là các đoạn ngắn (vài câu): đoạn quá dài sẽ bị cắt ở 512 token.
    `source_urls` để trống vì đầu vào không kèm URL; nơi gọi tự gắn nếu cần.
    """
    if top_k < 1:
        raise ValueError(f"top_k phải >= 1, nhận được {top_k}.")
    if not claims:
        return []

    passages = [p.strip() for p in passages if p.strip()]
    if not passages:
        return [
            ClaimVerdict(claim=c.text, verdict="not_mentioned", evidence="Không có đoạn văn nguồn.")
            for c in claims
        ]

    notify = on_step or _silent
    ranked = _rank_passages([c.text for c in claims], passages, top_k, notify)
    verdicts: list[ClaimVerdict] = []
    for number, (claim, top_passages) in enumerate(zip(claims, ranked, strict=True), start=1):
        notify(f"Đang phán định nhận định {number}/{len(claims)} bằng NLI...")
        verdict, index = _decide_verdict(_classify(claim.text, top_passages))
        verdicts.append(
            ClaimVerdict(claim=claim.text, verdict=verdict, evidence=top_passages[index])
        )
    return verdicts
