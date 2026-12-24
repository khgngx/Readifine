"""Unit test cho bộ trích xuất văn bản (không cần mạng)."""

import pytest

from readifine.extractor import extract_from_text


def test_extract_from_text_uses_first_line_as_title() -> None:
    raw = "Động đất nhẹ tại khu vực miền núi\nSáng 10/5, cơ quan chức năng ghi nhận rung chấn."
    article = extract_from_text(raw)
    assert article.title == "Động đất nhẹ tại khu vực miền núi"
    assert "cơ quan chức năng" in article.text
    assert article.url is None


def test_extract_from_text_respects_explicit_title() -> None:
    article = extract_from_text("Nội dung chi tiết bài viết.", title="Tiêu đề riêng")
    assert article.title == "Tiêu đề riêng"
    assert article.text == "Nội dung chi tiết bài viết."


def test_extract_from_text_rejects_empty() -> None:
    with pytest.raises(ValueError):
        extract_from_text("   \n  ")
