"""Unit test cho cache, lịch sử, xử lý không có nguồn ở Luồng 2 và heuristic từ giới hạn biên."""

from pathlib import Path

from readifine.cross_check.cache import (
    article_cache_key,
    load_cached,
    load_history,
    normalize_url,
    record_history,
    save_cached,
)
from readifine.cross_check.search import _split_into_passages
from readifine.cross_check.verifier import verify_claims
from readifine.logic_check.heuristics import sensational_language
from readifine.logic_check.nli import _candidate_premises, _extract_entailment_score
from readifine.schemas import Article, Claim, LogicReport, Signal


def test_normalize_url_and_cache_roundtrip(tmp_path: Path) -> None:
    assert normalize_url("HTTPS://VnExpress.net/bai-bao-1.html#box_comment ") == (
        "https://vnexpress.net/bai-bao-1.html"
    )
    art = Article(url="https://vnexpress.net/bai-bao-1.html", title="T", text="Nội dung")
    key = article_cache_key(art)
    report = LogicReport(
        signals=[Signal(name="Ngôn ngữ trung tính", score=1.0, explanation="Ổn")],
        credibility_score=1.0,
        summary="Tốt",
    )
    save_cached("logic", key, report, signature="sig1", cache_dir=tmp_path)

    loaded = load_cached("logic", key, LogicReport, signature="sig1", cache_dir=tmp_path)
    assert loaded is not None
    assert loaded.credibility_score == 1.0

    # Khác signature phải miss cache (ví dụ khi đổi NLI_MODEL sau fine-tune)
    missed = load_cached("logic", key, LogicReport, signature="sig2", cache_dir=tmp_path)
    assert missed is None


def test_history_deduplicates_most_recent_first(tmp_path: Path) -> None:
    a1 = Article(url="https://example.com/1", title="Bài 1", text="Nội dung 1")
    a2 = Article(url="https://example.com/2", title="Bài 2", text="Nội dung 2")
    record_history(a1, credibility_score=0.7, verdicts_count=3, cache_dir=tmp_path)
    record_history(a2, credibility_score=0.9, verdicts_count=5, cache_dir=tmp_path)
    record_history(a1, credibility_score=0.8, verdicts_count=4, cache_dir=tmp_path)

    hist = load_history(cache_dir=tmp_path)
    assert len(hist) == 2
    assert hist[0]["title"] == "Bài 1"
    assert hist[0]["credibility_score"] == 0.8


def test_verify_claims_returns_not_mentioned_without_calling_gemini_when_no_sources() -> None:
    claims = [Claim(text="Sáng 10/5 xảy ra động đất 4,2 độ tại Kon Plông.")]
    verdicts, summary = verify_claims(
        claims=claims,
        sources=[],
        grounded_context="KHÔNG TÌM THẤY NGUỒN LIÊN QUAN",
    )
    assert len(verdicts) == 1
    assert verdicts[0].verdict == "not_mentioned"
    assert verdicts[0].source_urls == []
    assert "Chưa tìm thấy" in summary


def test_split_into_passages_chunks_long_paragraph() -> None:
    long_text = " ".join(
        f"Câu thứ {i} trình bày một chi tiết thực tế cụ thể trong bản tin thời sự."
        for i in range(20)
    )
    passages = _split_into_passages(long_text, max_chars=240, min_chars=40)
    assert len(passages) >= 4
    assert all(len(p) <= 240 for p in passages)


def test_sensational_language_does_not_penalize_emergency_stop_news() -> None:
    metro = sensational_language(
        "Pin dự phòng của khách cháy trên metro Bến Thành - Suối Tiên",
        "Tàu dừng khẩn cấp tại ga để nhân viên xử lý an toàn theo quy trình.",
    )
    assert metro.score == 1.0


def test_extract_entailment_score_supports_both_xnli_and_finetuned_labels() -> None:
    assert _extract_entailment_score([[{"label": "entailment", "score": 0.81}]]) == 0.81
    assert _extract_entailment_score([[{"label": "supported", "score": 0.74}]]) == 0.74


def test_candidate_premises_skips_echoed_headline_and_builds_windows() -> None:
    title = "Pin dự phòng của khách cháy trên metro Bến Thành - Suối Tiên"
    body = (
        f"{title}\n"
        "TP HCM Pin dự phòng của nam hành khách bốc cháy khi tàu metro dừng tại ga Nhà hát.\n"
        "Sự cố xảy ra khoảng 9h50 trên đoàn tàu số hiệu 0901 hướng đi Suối Tiên."
    )
    windows = _candidate_premises(title, body)
    assert len(windows) >= 2
    assert all(w.lower() != title.lower() for w in windows)

