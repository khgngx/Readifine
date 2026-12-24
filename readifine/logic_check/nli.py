"""Kiểm tra nhất quán tiêu đề ↔ nội dung bằng model NLI đa ngôn ngữ."""

import re
from functools import lru_cache
from typing import Any

from readifine.config import get_settings
from readifine.schemas import Signal


@lru_cache(maxsize=1)
def _load_nli_pipeline() -> Any:
    """Lazy-load pipeline NLI để chỉ tải model khi người dùng bấm phân tích."""
    from transformers import pipeline

    model_name = get_settings().nli_model
    return pipeline("text-classification", model=model_name, top_k=None)


def _extract_entailment_score(outputs: Any) -> float:
    """Rút xác suất nhãn entailment/supported từ kết quả text-classification."""
    items = outputs[0] if outputs and isinstance(outputs[0], list) else outputs
    if not isinstance(items, list):
        raise ValueError(f"Định dạng đầu ra NLI không mong đợi: {type(outputs).__name__}")

    for item in items:
        label = str(item.get("label", "")).lower()
        if "entail" in label or "support" in label:
            return float(item["score"])
    raise ValueError("Không tìm thấy nhãn 'entailment'/'supported' trong đầu ra của model NLI.")


def _extract_contradiction_score(outputs: Any) -> float:
    """Rút xác suất nhãn contradiction/refuted (nếu có) từ đầu ra NLI."""
    items = outputs[0] if outputs and isinstance(outputs[0], list) else outputs
    if not isinstance(items, list):
        return 0.0
    for item in items:
        label = str(item.get("label", "")).lower()
        if "contradict" in label or "refut" in label:
            return float(item["score"])
    return 0.0


def _candidate_premises(title: str, body: str, max_windows: int = 6) -> list[str]:
    """Tách thân bài thành các đoạn ngắn (~40–180 từ) phù hợp độ dài huấn luyện XNLI.

    Loại bỏ dòng trùng y hệt tiêu đề (tránh chấm điểm tiêu đề tự suy ra chính nó) và
    ghép thêm cặp 2 đoạn liền kề để bao phủ tiêu đề tổng hợp nhiều ý.
    """
    norm_title = re.sub(r"\s+", " ", title.strip().lower())
    raw_paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n+", body) if p.strip()]
    paras = [
        p
        for p in raw_paras
        if len(p) >= 25 and re.sub(r"\s+", " ", p.lower()) != norm_title
    ]

    if not paras:
        words = body.split()
        if not words:
            return []
        paras = [" ".join(words[i : i + 120]) for i in range(0, min(len(words), 480), 120)]

    windows: list[str] = []
    for p in paras[:4]:
        windows.append(" ".join(p.split()[:160]))
    for i in range(min(len(paras) - 1, 2)):
        pair = f"{paras[i]} {paras[i + 1]}"
        windows.append(" ".join(pair.split()[:200]))

    deduped: list[str] = []
    for w in windows:
        if w and w not in deduped:
            deduped.append(w)
    return deduped[:max_windows]


def headline_consistency(title: str, body: str) -> Signal:
    """Đo mức độ các đoạn chính trong bài báo ủng hộ (entail) tiêu đề."""
    hypothesis = title.strip()
    premises = _candidate_premises(hypothesis, body)
    if not premises or not hypothesis:
        return Signal(
            name="Nhất quán tiêu đề ↔ nội dung",
            score=None,
            explanation="Thiếu tiêu đề hoặc nội dung để kiểm tra NLI.",
        )

    nli = _load_nli_pipeline()
    inputs = [{"text": prem, "text_pair": hypothesis} for prem in premises]
    batch_outputs = nli(inputs, truncation=True, max_length=384)
    if isinstance(batch_outputs, dict):
        batch_outputs = [[batch_outputs]]

    entail_scores = [_extract_entailment_score(out) for out in batch_outputs]
    contra_scores = [_extract_contradiction_score(out) for out in batch_outputs]
    best_entail = max(entail_scores)
    worst_contra = max(contra_scores)

    if worst_contra >= 0.55 and worst_contra > best_entail:
        final_score = max(0.0, 1.0 - worst_contra)
        verdict = (
            f"Phát hiện đoạn trong thân bài có dấu hiệu mâu thuẫn với tiêu đề "
            f"(contradiction: {worst_contra:.2f})."
        )
    elif best_entail >= 0.65:
        final_score = best_entail
        verdict = f"Nội dung trong bài ủng hộ rõ tiêu đề (entailment: {best_entail:.2f})."
    elif best_entail >= 0.35:
        final_score = best_entail
        verdict = (
            f"Mức độ khớp trung bình — tiêu đề có thể rút gọn hoặc nhấn mạnh một góc nhìn "
            f"(entailment: {best_entail:.2f})."
        )
    else:
        final_score = best_entail
        verdict = (
            f"Mức độ khớp thấp — cần đọc kỹ xem tiêu đề có phóng đại hoặc gây hiểu nhầm không "
            f"(entailment: {best_entail:.2f})."
        )

    return Signal(
        name="Nhất quán tiêu đề ↔ nội dung",
        score=round(final_score, 2),
        explanation=verdict,
    )
