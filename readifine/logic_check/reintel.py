"""Tín hiệu phân loại độ tin cậy bài viết bằng model đã fine-tune trên ReINTEL (VLSP 2020)."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from readifine.config import get_settings
from readifine.schemas import Signal

SIGNAL_NAME = "Phân loại độ tin cậy (ReINTEL)"

_RELIABLE_ALIASES = ("reliable", "label_0", "0", "real", "true", "credible")
_UNRELIABLE_ALIASES = ("unreliable", "label_1", "1", "fake", "false", "non_credible")


@lru_cache(maxsize=2)
def _load_reintel_pipeline(model_name: str) -> Any:
    """Lazy-load pipeline phân loại 2 nhãn ReINTEL theo tên model."""
    from transformers import pipeline

    return pipeline("text-classification", model=model_name, top_k=None)


def _extract_reliable_score(outputs: Any) -> float:
    """Rút xác suất lớp `reliable` (`0`) từ đầu ra `text-classification`."""
    items = outputs[0] if outputs and isinstance(outputs[0], list) else outputs
    if not isinstance(items, list):
        raise ValueError(f"Định dạng đầu ra ReINTEL không mong đợi: {type(outputs).__name__}")

    for item in items:
        raw_label = str(item.get("label", "")).strip().lower()
        if raw_label in _RELIABLE_ALIASES:
            return float(item["score"])

    for item in items:
        raw_label = str(item.get("label", "")).strip().lower()
        if raw_label in _UNRELIABLE_ALIASES:
            return max(0.0, min(1.0, 1.0 - float(item["score"])))

    raise ValueError("Không nhận diện được nhãn 'reliable'/'unreliable' từ model ReINTEL.")


def reintel_reliability(title: str, text: str) -> Signal | None:
    """Chấm xác suất tin cậy từ model `REINTEL_MODEL`; trả `None` nếu chưa cấu hình."""
    model_name = get_settings().reintel_model
    if not model_name:
        return None

    combined = f"{title.strip()}\n{text.strip()[:1800]}".strip()
    if not combined:
        return Signal(
            name=SIGNAL_NAME,
            score=None,
            explanation="Không có văn bản để chạy model phân loại ReINTEL.",
        )

    # Nếu người dùng cấu hình một checkpoint PhoBERT có tách từ, tự tách từ khi có underthesea.
    if "phobert" in model_name.lower():
        try:
            from underthesea import word_tokenize  # type: ignore[import-not-found]

            combined = word_tokenize(combined, format="text")
        except Exception:  # noqa: BLE001
            pass

    clf = _load_reintel_pipeline(model_name)
    outputs = clf(combined, truncation=True, max_length=256)
    rel_score = _extract_reliable_score(outputs)

    if rel_score >= 0.7:
        verdict = "Văn phong & đặc trưng ngữ nghĩa gần với nhóm tin đáng tin cậy trên ReINTEL."
    elif rel_score >= 0.45:
        verdict = "Đặc trưng ngữ nghĩa ở vùng trung gian trên ReINTEL — cần đối chiếu nguồn."
    else:
        verdict = "Đặc trưng văn bản giống nhóm tin kém tin cậy / tin đồn mạng xã hội trên ReINTEL."

    return Signal(
        name=SIGNAL_NAME,
        score=round(rel_score, 2),
        explanation=f"{verdict} (p_reliable={rel_score:.2f}, model: {model_name})",
    )
