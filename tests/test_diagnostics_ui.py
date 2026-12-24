"""Unit test cho module chẩn đoán ngữ nghĩa (diagnostics) và giao diện biểu đồ."""

from unittest.mock import patch

from readifine.logic_check.diagnostics import (
    EntityItem,
    build_annotated_article_html,
    compute_article_diagnostics,
    compute_stylometry,
)
from readifine.schemas import Article, Signal
from readifine.ui_views import _compact_html, _domain_label


def test_annotated_html_escapes_script_and_highlights_entities() -> None:
    raw_text = "Theo Bộ Tài chính ngày 24/12, kinh phí đạt 186 tỷ đồng. <script>alert(1)</script>"
    ents = [EntityItem(text="Bộ Tài chính", group="ORG", score=0.98, start=5, end=17)]
    out = build_annotated_article_html(raw_text, ents)

    assert "<script>" not in out
    assert "&lt;script&gt;" in out
    assert "rf-tok-org" in out
    assert "rf-tok-attr" in out
    assert "rf-tok-num" in out


def test_stylometry_counts_sensational_and_numbers() -> None:
    stats = compute_stylometry(
        "CỰC SỐC!!! Tin chấn động",
        "Ngày 24/12, theo báo cáo có 150 người tham gia khảo sát.",
        entity_count=2,
    )
    assert stats.word_count >= 10
    assert stats.attribution_count >= 1
    assert stats.exclamation_count == 3
    assert "cực sốc" in stats.sensational_hits
    assert "chấn động" in stats.sensational_hits


def test_compute_article_diagnostics_with_mocked_models() -> None:
    fake_nli = lambda inputs, **kw: [  # noqa: E731
        [
            {"label": "entailment", "score": 0.85},
            {"label": "neutral", "score": 0.12},
            {"label": "contradiction", "score": 0.03},
        ]
        for _ in inputs
    ]
    fake_ner = lambda text: [  # noqa: E731
        {"entity_group": "LOC", "word": "Tây Ninh", "score": 0.99, "start": 0, "end": 8}
    ]
    art = Article(
        title="Tây Ninh mở rộng cầu 8 làn xe",
        text="Tây Ninh phối hợp khởi công mở rộng cầu Hữu nghị lên 8 làn xe vào ngày 24/12/2026.",
    )
    with (
        patch("readifine.logic_check.diagnostics._load_nli_pipeline", return_value=fake_nli),
        patch("readifine.logic_check.diagnostics._load_ner_pipeline", return_value=fake_ner),
    ):
        diag = compute_article_diagnostics(art)

    assert len(diag.paragraphs_nli) == 1
    assert diag.paragraphs_nli[0].entailment == 0.85
    assert len(diag.entities) == 1
    assert diag.entities[0].group == "LOC"


def test_ui_helpers_prevent_markdown_code_blocks() -> None:
    html_out = _compact_html("    <div class='x'>\n\n        <span>OK</span>\n    </div>")
    for line in html_out.splitlines():
        assert not line.startswith("    ")
    assert _domain_label("https://www.dantri.com.vn/thoi-su/bai-1.htm") == "dantri.com.vn"
    _ = Signal(name="NLI", score=0.9, explanation="OK")
