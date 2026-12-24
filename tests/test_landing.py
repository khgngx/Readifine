"""Unit test cho landing page Minimal + Liquid Glass."""

from readifine.landing import build_standalone_landing_html, build_streamlit_landing_html


def test_streamlit_landing_html_has_no_markdown_code_indent() -> None:
    html = build_streamlit_landing_html(cta_href="?mode=app")
    assert "Bắt đầu vào dự án" in html
    assert 'href="?mode=app"' in html
    assert "backdrop-filter" in html
    for line in html.splitlines():
        assert not line.startswith("    "), f"4-space indent would trigger code block: {line[:40]}"
        assert line.strip() != "", "Blank lines inside HTML block can break Streamlit Markdown"


def test_standalone_landing_html_is_complete_document() -> None:
    doc = build_standalone_landing_html(cta_href="http://localhost:8501/?mode=app")
    assert doc.startswith("<!DOCTYPE html>")
    assert "Bắt đầu vào dự án" in doc
    assert 'href="http://localhost:8501/?mode=app"' in doc
