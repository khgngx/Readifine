"""Phân tích chuyên sâu ngữ nghĩa & ngôn ngữ học định lượng cho chế độ Trực quan hóa."""

from __future__ import annotations

import html
import re
from typing import Any

from pydantic import BaseModel, Field

from readifine.logic_check.heuristics import SENSATIONAL_PHRASES
from readifine.logic_check.ner import _ATTRIBUTION_RE, _load_ner_pipeline
from readifine.logic_check.nli import _load_nli_pipeline
from readifine.schemas import Article

_NUM_SPAN_RE = re.compile(
    r"\b(?:(?:ngày\s+)?\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
    r"|(?:ngày\s+)?\d{1,2}[/-]\d{1,2}"
    r"|(?:năm|tháng|ngày)\s+\d{1,4}"
    r"|\d+(?:[.,]\d+)?\s*(?:%|phần trăm|tỷ|triệu|nghìn|ngàn|USD|đồng|VNĐ|km|m|người|ca|vụ|làn))\b",
    flags=re.IGNORECASE,
)


class ParagraphNliRow(BaseModel):
    """Phân bố xác suất NLI 3 lớp giữa từng đoạn văn của bài báo và tiêu đề."""

    index: int
    label: str
    preview: str
    word_count: int
    entailment: float = Field(ge=0.0, le=1.0)
    neutral: float = Field(ge=0.0, le=1.0)
    contradiction: float = Field(ge=0.0, le=1.0)


class EntityItem(BaseModel):
    """Một thực thể định danh (PER / ORG / LOC) trích xuất từ bài báo."""

    text: str
    group: str
    score: float = Field(ge=0.0, le=1.0)
    start: int | None = None
    end: int | None = None


class StylometricStats(BaseModel):
    """Các chỉ số ngôn ngữ học định lượng (stylometry) của văn bản bài báo."""

    word_count: int
    sentence_count: int
    paragraph_count: int
    avg_sentence_len: float
    type_token_ratio: float
    entity_density_per_100w: float
    number_density_per_100w: float
    attribution_count: int
    exclamation_count: int
    uppercase_word_count: int
    sensational_hits: list[str] = Field(default_factory=list)


class ArticleDiagnostics(BaseModel):
    """Gói dữ liệu chẩn đoán khoa học & ngữ nghĩa phục vụ các tab biểu đồ/giải phẫu."""

    paragraphs_nli: list[ParagraphNliRow]
    entities: list[EntityItem]
    annotated_html: str
    stylometry: StylometricStats


def _parse_three_way_probs(outputs: Any) -> tuple[float, float, float]:
    """Trích bộ 3 xác suất `(entailment, neutral, contradiction)` từ đầu ra model NLI."""
    items = outputs[0] if outputs and isinstance(outputs[0], list) else outputs
    ent, neu, con = 0.0, 0.0, 0.0
    if isinstance(items, list):
        for item in items:
            lbl = str(item.get("label", "")).lower()
            sc = float(item.get("score", 0.0))
            if "entail" in lbl or "support" in lbl:
                ent = sc
            elif "contradict" in lbl or "refut" in lbl:
                con = sc
            elif "neutral" in lbl or "nei" in lbl:
                neu = sc
    return round(ent, 4), round(neu, 4), round(con, 4)


def _normalize_entity_group(raw_group: str) -> str | None:
    upper = raw_group.upper()
    if "PER" in upper or "NAME" in upper:
        return "PER"
    if "ORG" in upper:
        return "ORG"
    if "LOC" in upper:
        return "LOC"
    return None


def build_annotated_article_html(text: str, entities: list[EntityItem]) -> str:
    """Tô màu trực quan thực thể NER, cụm dẫn nguồn, số liệu và từ giật tít (an toàn XSS)."""
    snippet = text[:2400]
    spans: list[tuple[int, int, str, str]] = []

    # Ưu tiên 1: từ giật tít
    lowered = snippet.lower()
    for phrase in SENSATIONAL_PHRASES:
        for m in re.finditer(rf"(?<!\w){re.escape(phrase)}(?!\w)", lowered):
            spans.append((m.start(), m.end(), "ALERT", "Cảm thán/Giật tít"))

    # Ưu tiên 2: thực thể NER có vị trí ký tự hợp lệ
    for ent in entities:
        if ent.start is not None and ent.end is not None:
            s, e = int(ent.start), int(ent.end)
            if 0 <= s < e <= len(snippet):
                spans.append((s, e, ent.group, f"{ent.group} ({ent.score:.2f})"))

    # Ưu tiên 3: cụm động từ / giới từ dẫn nguồn
    for m in _ATTRIBUTION_RE.finditer(snippet):
        spans.append((m.start(), m.end(), "ATTR", "Dẫn nguồn"))

    # Ưu tiên 4: số liệu & mốc thời gian
    for m in _NUM_SPAN_RE.finditer(snippet):
        spans.append((m.start(), m.end(), "NUM", "Số liệu/Thời gian"))

    # Chọn tập span không chồng lấn (giữ thứ tự ưu tiên trên, sau đó theo vị trí xuất hiện)
    accepted: list[tuple[int, int, str, str]] = []
    occupied = bytearray(len(snippet))
    for s, e, kind, tip in spans:
        if any(occupied[s:e]):
            continue
        for idx in range(s, e):
            occupied[idx] = 1
        accepted.append((s, e, kind, tip))
    accepted.sort(key=lambda item: item[0])

    parts: list[str] = []
    cursor = 0
    for s, e, kind, tip in accepted:
        if s > cursor:
            parts.append(html.escape(snippet[cursor:s]).replace("\n", "<br/>"))
        surface = html.escape(snippet[s:e])
        tip_esc = html.escape(tip)
        tag_cls = f"rf-tok rf-tok-{kind.lower()}"
        badge = kind if kind in ("PER", "ORG", "LOC") else ""
        badge_html = f'<span class="rf-tok-tag">{badge}</span>' if badge else ""
        parts.append(f'<span class="{tag_cls}" title="{tip_esc}">{surface}{badge_html}</span>')
        cursor = e

    if cursor < len(snippet):
        parts.append(html.escape(snippet[cursor:]).replace("\n", "<br/>"))
    if len(text) > len(snippet):
        parts.append('<span class="rf-tok-more"> … (đã rút gọn hiển thị 2.400 ký tự đầu)</span>')

    return "".join(parts)


def compute_stylometry(title: str, text: str, entity_count: int) -> StylometricStats:
    """Tính các đặc trưng ngôn ngữ học định lượng của bài báo."""
    combined = f"{title}\n{text}".strip()
    words = re.findall(r"\b[\wÀ-ỹ]+\b", text)
    word_count = max(1, len(words))
    unique_words = {w.lower() for w in words}
    ttr = round(len(unique_words) / word_count, 3)

    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+|\n+", text)
        if len(s.strip().split()) >= 3
    ]
    sentence_count = max(1, len(sentences))
    paragraphs = [p.strip() for p in re.split(r"\n+", text) if len(p.strip()) >= 20]
    paragraph_count = max(1, len(paragraphs))

    num_hits = len(_NUM_SPAN_RE.findall(text))
    attr_hits = len(_ATTRIBUTION_RE.findall(text))
    exclamations = combined.count("!")
    uppercase_words = [
        w for w in re.findall(r"\b[A-ZÀ-Ỹ]{3,}\b", combined) if w.isupper()
    ]
    lowered = combined.lower()
    sensational = [
        phrase
        for phrase in SENSATIONAL_PHRASES
        if re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", lowered)
    ]

    return StylometricStats(
        word_count=len(words),
        sentence_count=sentence_count,
        paragraph_count=paragraph_count,
        avg_sentence_len=round(word_count / sentence_count, 1),
        type_token_ratio=ttr,
        entity_density_per_100w=round((entity_count / word_count) * 100.0, 2),
        number_density_per_100w=round((num_hits / word_count) * 100.0, 2),
        attribution_count=attr_hits,
        exclamation_count=exclamations,
        uppercase_word_count=len(uppercase_words),
        sensational_hits=sensational,
    )


def compute_article_diagnostics(article: Article) -> ArticleDiagnostics:
    """Chạy NLI theo từng đoạn văn + trích xuất span thực thể NER + thống kê stylometry."""
    norm_title = re.sub(r"\s+", " ", article.title.strip().lower())
    raw_paras = [
        re.sub(r"\s+", " ", p).strip()
        for p in re.split(r"\n+", article.text)
        if len(p.strip()) >= 25
    ]
    paras = [p for p in raw_paras if re.sub(r"\s+", " ", p.lower()) != norm_title][:7]
    if not paras and article.text.strip():
        words = article.text.split()
        paras = [" ".join(words[i : i + 110]) for i in range(0, min(len(words), 440), 110)]

    paragraphs_nli: list[ParagraphNliRow] = []
    if paras and article.title.strip():
        try:
            nli = _load_nli_pipeline()
            inputs = [
                {"text": " ".join(p.split()[:160]), "text_pair": article.title.strip()}
                for p in paras
            ]
            outputs = nli(inputs, truncation=True, max_length=384)
            if isinstance(outputs, dict):
                outputs = [[outputs]]
            for idx, (para, out) in enumerate(zip(paras, outputs, strict=False), start=1):
                ent, neu, con = _parse_three_way_probs(out)
                paragraphs_nli.append(
                    ParagraphNliRow(
                        index=idx,
                        label=f"Đoạn {idx}",
                        preview=(para[:135] + "…") if len(para) > 135 else para,
                        word_count=len(para.split()),
                        entailment=ent,
                        neutral=neu,
                        contradiction=con,
                    )
                )
        except Exception:  # noqa: BLE001
            paragraphs_nli = []

    entities: list[EntityItem] = []
    try:
        ner = _load_ner_pipeline()
        raw_ents = ner(article.text[:2400])
        for ent in raw_ents:
            grp = _normalize_entity_group(str(ent.get("entity_group", "")))
            word = str(ent.get("word", "")).strip()
            if not grp or len(word) < 2:
                continue
            entities.append(
                EntityItem(
                    text=word,
                    group=grp,
                    score=round(float(ent.get("score", 0.0)), 4),
                    start=ent.get("start"),
                    end=ent.get("end"),
                )
            )
    except Exception:  # noqa: BLE001
        entities = []

    annotated_html = build_annotated_article_html(article.text, entities)
    stylometry = compute_stylometry(article.title, article.text, entity_count=len(entities))

    return ArticleDiagnostics(
        paragraphs_nli=paragraphs_nli,
        entities=entities,
        annotated_html=annotated_html,
        stylometry=stylometry,
    )
