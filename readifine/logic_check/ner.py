"""Kiểm tra mức độ dẫn nguồn và thực thể cụ thể bằng NER Hugging Face."""

import re
from functools import lru_cache
from typing import Any

from readifine.config import get_settings
from readifine.schemas import Signal

_ATTRIBUTION_RE = re.compile(
    r"\b(?:theo|cho biết|nguồn tin|thông tin từ|trích dẫn|khẳng định|xác nhận|"
    r"báo cáo của|công bố của|phát biểu của|đại diện)\b",
    flags=re.IGNORECASE,
)


@lru_cache(maxsize=1)
def _load_ner_pipeline() -> Any:
    """Lazy-load pipeline NER tiếng Việt để tránh chậm khi khởi động app."""
    from transformers import pipeline

    model_name = get_settings().ner_model
    return pipeline("ner", model=model_name, aggregation_strategy="simple")


def source_attribution(text: str) -> Signal:
    """Đánh giá việc nêu rõ người, tổ chức, địa điểm và cụm dẫn nguồn."""
    # Giới hạn độ dài để chạy nhanh trên CPU
    snippet = text[:2000]
    ner = _load_ner_pipeline()
    entities = ner(snippet)

    counts = {"PER": 0, "ORG": 0, "LOC": 0}
    tag_aliases = {"PER": ("PER", "NAME"), "ORG": ("ORG",), "LOC": ("LOC",)}
    sample_entities: list[str] = []
    for ent in entities:
        group = str(ent.get("entity_group", "")).upper()
        for key, aliases in tag_aliases.items():
            if any(alias in group for alias in aliases):
                counts[key] += 1
                word = str(ent.get("word", "")).strip()
                if word and word not in sample_entities and len(sample_entities) < 6:
                    sample_entities.append(word)
                break

    attribution_hits = len(_ATTRIBUTION_RE.findall(snippet))
    total_entities = sum(counts.values())

    entity_score = min(1.0, total_entities / 8.0)
    attr_score = min(1.0, attribution_hits / 4.0)
    score = round(0.6 * entity_score + 0.4 * attr_score, 2)

    parts = [
        f"Thực thể nhận diện: {counts['PER']} người, {counts['ORG']} tổ chức, "
        f"{counts['LOC']} địa điểm",
        f"Cụm dẫn nguồn: {attribution_hits}",
    ]
    if sample_entities:
        parts.append(f"Ví dụ: {', '.join(sample_entities)}")
    explanation = ". ".join(parts) + "."

    return Signal(name="Dẫn nguồn & thực thể", score=score, explanation=explanation)
