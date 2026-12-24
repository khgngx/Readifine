"""Kiểm tra nhất quán tiêu đề ↔ nội dung bằng model NLI đa ngôn ngữ."""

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


def headline_consistency(title: str, body: str) -> Signal:
    """Đo mức độ đoạn mở đầu của bài báo ủng hộ (entail) tiêu đề."""
    premise = " ".join(body.split()[:350]).strip()
    hypothesis = title.strip()
    if not premise or not hypothesis:
        return Signal(
            name="Nhất quán tiêu đề ↔ nội dung",
            score=None,
            explanation="Thiếu tiêu đề hoặc nội dung để kiểm tra NLI.",
        )

    nli = _load_nli_pipeline()
    outputs = nli({"text": premise, "text_pair": hypothesis}, truncation=True, max_length=512)
    entail_score = _extract_entailment_score(outputs)

    if entail_score >= 0.65:
        verdict = "Nội dung mở đầu bám sát tiêu đề."
    elif entail_score >= 0.35:
        verdict = "Mức độ khớp trung bình — tiêu đề có thể phóng đại hoặc rút gọn quá mức."
    else:
        verdict = "Mức độ khớp thấp — cần đọc kỹ xem tiêu đề có gây hiểu nhầm không."

    # TODO: Bổ sung kiểm tra tự mâu thuẫn giữa các cặp câu có chung thực thể trong thân bài.
    return Signal(
        name="Nhất quán tiêu đề ↔ nội dung",
        score=round(entail_score, 2),
        explanation=f"{verdict} (xác suất entailment: {entail_score:.2f})",
    )
