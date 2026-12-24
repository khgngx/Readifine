"""Unit test cho thang kích thước chung, vòng tiến độ và màu của lịch sử phân tích."""

import re
from pathlib import Path

from readifine.cross_check.cache import load_history, record_history
from readifine.landing import LANDING_CSS, build_streamlit_landing_html
from readifine.schemas import Article
from readifine.ui_progress import (
    STEP_FLOW1,
    STEP_HF,
    STEP_READ,
    STEP_RSS,
    ProgressTracker,
    format_paper_name,
)
from readifine.ui_theme import APP_CSS, SCALE_CSS
from readifine.ui_views import _md_escape, history_state


class _Slot:
    """Thay cho `st.empty()`: ghi lại nội dung được vẽ."""

    def __init__(self) -> None:
        self.html: list[str] = []

    def markdown(self, body: str, unsafe_allow_html: bool = False) -> None:
        self.html.append(body)

    def empty(self) -> None:
        self.html.append("")


def test_landing_and_app_share_one_size_scale() -> None:
    assert SCALE_CSS in APP_CSS
    assert SCALE_CSS in LANDING_CSS
    names = set(re.findall(r"(--rf-(?:fs|ctl|r|content)[\w-]*):", SCALE_CSS))
    used = set(re.findall(r"var\((--rf-(?:fs|ctl|r-|content)[\w-]*)\)", APP_CSS + LANDING_CSS))
    assert used <= names
    assert "--rf-fs-display: 44px" in build_streamlit_landing_html()


def test_history_state_follows_cross_check_not_score() -> None:
    def state(**counts: int) -> str:
        return history_state({"credibility_score": 0.92, "verdict_counts": counts})

    assert state(supported=3, not_mentioned=2) == "ok"
    assert state(supported=1, contradicted=2) == "bad"
    assert state(supported=1, not_mentioned=4) == "warn"
    assert state(supported=1, contradicted=1) == "warn"
    assert history_state({"credibility_score": 0.92}) == "none"
    assert history_state({"verdict_counts": None, "verdicts_count": 3}) == "none"


def test_history_keeps_cross_check_result_when_reopened_without_flow2(tmp_path: Path) -> None:
    art = Article(url="https://example.com/1", title="Bài 1", text="Nội dung 1")
    counts = {"supported": 2, "contradicted": 1}
    record_history(art, 0.7, 3, cache_dir=tmp_path, verdict_counts=counts)
    record_history(art, 0.7, 0, cache_dir=tmp_path)
    item = load_history(cache_dir=tmp_path)[0]
    assert item["verdict_counts"] == counts
    assert item["verdicts_count"] == 3

    record_history(art, 0.7, 1, cache_dir=tmp_path, verdict_counts={"contradicted": 1})
    assert load_history(cache_dir=tmp_path)[0]["verdict_counts"] == {"contradicted": 1}


def test_progress_only_moves_forward_and_ends_at_100() -> None:
    ring, box = _Slot(), _Slot()
    steps = [STEP_READ, STEP_FLOW1, STEP_RSS, STEP_HF]
    tracker = ProgressTracker(ring_slot=ring, box_slot=box, steps=steps)
    seen = []
    for step in steps:
        tracker.begin(step)
        seen.append(tracker.percent)
        tracker.note("đang chạy")
        seen.append(tracker.percent)
    assert seen == sorted(seen)
    assert 0 < seen[0] and seen[-1] < 100
    assert "Bước 4/4" in ring.html[-1]
    tracker.finish()
    assert "100%" in ring.html[-1]
    assert box.html[-1] == ""


def test_markdown_in_article_title_is_escaped() -> None:
    assert _md_escape("Giá *vàng* [tăng]\n:red[x]") == r"Giá \*vàng\* \[tăng\] \:red\[x\]"


def test_bunny_loader_displays_escaped_paper_name() -> None:
    assert format_paper_name(url="https://www.vnexpress.net/tin-tuc-1.html") == "vnexpress.net"
    assert format_paper_name(source="Báo Thanh Niên") == "Báo Thanh Niên"
    ring, box = _Slot(), _Slot()
    tracker = ProgressTracker(ring_slot=ring, box_slot=box, steps=[STEP_READ, STEP_FLOW1])
    tracker.set_paper("VnExpress <script>")
    tracker.begin(STEP_READ)
    rendered = box.html[-1]
    assert "rf-bunny-loader" in rendered
    assert "rf-page-flip" in rendered
    assert "VnExpress &lt;script&gt;" in rendered
    assert "<script>" not in rendered
