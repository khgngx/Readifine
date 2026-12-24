"""Các tín hiệu heuristic nhanh, không cần tải model."""

import re

from readifine.schemas import Signal

# Danh sách từ/cụm từ giật tít thường gặp trong tin tức tiếng Việt.
# TODO: Thay thế hoặc bổ sung bằng mô hình phân loại fine-tuned trên ReINTEL / PhoBERT.
SENSATIONAL_PHRASES = [
    "cực sốc",
    "gây sốc",
    "sự thật gây sốc",
    "kinh hoàng",
    "không thể tin nổi",
    "không thể tin được",
    "chấn động",
    "rúng động",
    "bàng hoàng",
    "gây bão mạng",
    "dậy sóng mạng",
    "tá hỏa",
    "choáng váng",
    "tin nóng hổi",
    "bí mật động trời",
    "hé lộ sự thật",
]

_DATE_OR_NUMBER_RE = re.compile(
    r"(\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b"
    r"|\b\d+(?:[.,]\d+)?\s*(?:%|phần trăm|tỷ|triệu|nghìn|ngàn|USD|đồng|VNĐ|km|m|người|ca|vụ)\b"
    r"|\b(?:năm|tháng|ngày)\s+\d{1,4}\b"
    r"|\b\d{2,}\b)",
    flags=re.IGNORECASE,
)


def numbers_present(text: str) -> Signal:
    """Đánh giá mức độ cụ thể qua sự xuất hiện của số liệu và mốc thời gian."""
    matches = _DATE_OR_NUMBER_RE.findall(text)
    count = len(matches)
    # 0 -> 0.2, tăng dần tới 1.0 khi có >= 6 số liệu/mốc thời gian cụ thể.
    score = min(1.0, 0.2 + (count / 6.0) * 0.8) if count > 0 else 0.2
    sample = ", ".join(dict.fromkeys(m.strip() for m in matches[:5]))
    if count > 0:
        explanation = f"Phát hiện {count} số liệu/mốc thời gian (ví dụ: {sample})."
    else:
        explanation = "Không phát hiện số liệu hoặc mốc thời gian cụ thể nào trong bài."
    return Signal(name="Số liệu & mốc thời gian", score=round(score, 2), explanation=explanation)


def sensational_language(title: str, text: str) -> Signal:
    """Chấm điểm mức độ bình tĩnh (ngược với giật tít/cảm xúc mạnh)."""
    combined = f"{title}\n{text}"
    lowered = combined.lower()
    found_phrases = [
        phrase
        for phrase in SENSATIONAL_PHRASES
        if re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", lowered)
    ]

    exclamations = combined.count("!")
    multi_exclamations = len(re.findall(r"!{2,}|\?{2,}", combined))

    # Đếm từ viết hoa toàn bộ dài (>= 3 ký tự) ở tiêu đề
    shout_words = [w for w in re.findall(r"\b[A-ZÀ-Ỹ]{3,}\b", title) if w.isupper()]

    penalty = (
        len(found_phrases) * 0.18
        + multi_exclamations * 0.15
        + min(exclamations, 5) * 0.04
        + min(len(shout_words), 4) * 0.06
    )
    score = max(0.0, min(1.0, 1.0 - penalty))

    details: list[str] = []
    if found_phrases:
        details.append(f"từ giật tít: {', '.join(found_phrases[:5])}")
    if multi_exclamations:
        details.append(f"{multi_exclamations} cụm dấu cảm thán lặp lại (!!/??)")
    elif exclamations:
        details.append(f"{exclamations} dấu chấm than")
    if shout_words:
        details.append(f"tiêu đề có từ viết hoa toàn bộ: {', '.join(shout_words[:4])}")

    if details:
        explanation = "Phát hiện dấu hiệu cảm xúc/giật tít: " + "; ".join(details) + "."
    else:
        explanation = "Văn phong trung tính, không phát hiện từ ngữ giật tít phổ biến."

    return Signal(name="Ngôn ngữ trung tính", score=round(score, 2), explanation=explanation)
