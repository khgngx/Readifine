"""Unit test cho tích hợp REINTEL_MODEL ở Luồng 1 và bộ 3 kịch bản Demo 1-Click."""

from unittest.mock import patch

import pytest

from readifine.config import Settings
from readifine.demo_presets import DEMO_PRESETS
from readifine.logic_check import scorer
from readifine.logic_check.heuristics import sensational_language
from readifine.logic_check.reintel import (
    SIGNAL_NAME,
    _extract_reliable_score,
    reintel_reliability,
)
from readifine.schemas import Article, Signal


def test_extract_reliable_score_supports_named_and_numeric_labels() -> None:
    out_named = [[{"label": "reliable", "score": 0.88}, {"label": "unreliable", "score": 0.12}]]
    assert _extract_reliable_score(out_named) == pytest.approx(0.88)

    out_unrel_only = [[{"label": "unreliable", "score": 0.75}]]
    assert _extract_reliable_score(out_unrel_only) == pytest.approx(0.25)

    out_generic = [[{"label": "LABEL_0", "score": 0.63}, {"label": "LABEL_1", "score": 0.37}]]
    assert _extract_reliable_score(out_generic) == pytest.approx(0.63)


def test_reintel_reliability_returns_none_when_unconfigured() -> None:
    empty_settings = Settings(
        gemini_api_key="",
        gemini_model="gemini-3.8-flash",
        nli_model="m1",
        ner_model="m2",
        reintel_model="",
    )
    with patch("readifine.logic_check.reintel.get_settings", return_value=empty_settings):
        assert reintel_reliability("Tiêu đề", "Nội dung bài viết") is None


def test_run_logic_check_includes_reintel_signal_when_configured() -> None:
    cfg = Settings(
        gemini_api_key="",
        gemini_model="gemini-3.8-flash",
        nli_model="m1",
        ner_model="m2",
        reintel_model="khgngx/visobert-reintel",
    )
    fake_clf = lambda text, **kw: [  # noqa: E731
        [{"label": "reliable", "score": 0.91}, {"label": "unreliable", "score": 0.09}]
    ]
    art = Article(title="Bản tin kinh tế quý IV", text="Theo Bộ Tài chính ngày 24/12, thu đạt 95%.")

    with (
        patch("readifine.logic_check.scorer.get_settings", return_value=cfg),
        patch("readifine.logic_check.reintel.get_settings", return_value=cfg),
        patch("readifine.logic_check.reintel._load_reintel_pipeline", return_value=fake_clf),
        patch(
            "readifine.logic_check.scorer.source_attribution",
            return_value=Signal(name="Dẫn nguồn & thực thể", score=0.8, explanation="OK"),
        ),
        patch(
            "readifine.logic_check.scorer.headline_consistency",
            return_value=Signal(name="Nhất quán tiêu đề ↔ nội dung", score=0.85, explanation="OK"),
        ),
    ):
        report = scorer.run_logic_check(art)

    names = [s.name for s in report.signals]
    assert SIGNAL_NAME in names
    reintel_sig = next(s for s in report.signals if s.name == SIGNAL_NAME)
    assert reintel_sig.score == 0.91
    assert report.credibility_score is not None and report.credibility_score >= 0.75


def test_demo_presets_are_well_formed_and_cover_three_scenarios() -> None:
    assert len(DEMO_PRESETS) == 3
    keys = {p.key for p in DEMO_PRESETS}
    assert keys == {"verified_news", "distorted_figures", "clickbait_rumor"}

    verified = next(p for p in DEMO_PRESETS if p.key == "verified_news")
    rumor = next(p for p in DEMO_PRESETS if p.key == "clickbait_rumor")

    s_verified = sensational_language(verified.article.title, verified.article.text)
    s_rumor = sensational_language(rumor.article.title, rumor.article.text)
    assert s_verified.score == 1.0
    assert s_rumor.score is not None and s_rumor.score < 0.35
