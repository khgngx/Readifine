# ruff: noqa: E501
"""Vòng tiến độ cạnh nút Deploy & khung các bước khi xử lý bài báo.

Phần trăm tính theo việc đã làm xong, không phải theo thời gian còn lại. Trọng số các bước chia theo
thời gian đo thực tế: đối chiếu bằng mô hình nguồn mở chiếm phần lớn (khoảng một phút trên máy CPU).
"""

from __future__ import annotations

import html
import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urlparse

_R = 17
_CIRC = 2 * math.pi * _R
_CHECK = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


def format_paper_name(source: str | None = None, url: str | None = None, title: str | None = None) -> str:
    """Rút gọn tên tờ báo đang đọc để hiển thị gọn trên nền trắng cạnh chú thỏ."""
    if source and source.strip():
        return source.strip()[:38]
    if url and url.strip():
        host = urlparse(url.strip()).netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        if host:
            return host[:38]
    if title and title.strip():
        clean = title.strip()
        return f"{clean[:36]}…" if len(clean) > 36 else clean
    return "READIFINE NEWS"


def bunny_reading_svg(paper_label: str) -> str:
    """SVG chú thỏ Readifine quàng khăn tím chấm tròn ngồi đọc & lật từng trang báo trên nền trắng."""
    masthead = html.escape(paper_label[:16].upper())
    return (
        '<svg class="rf-bunny-loader" viewBox="0 0 180 156" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        # Bóng nhẹ dưới nền trắng
        '<ellipse cx="90" cy="144" rx="52" ry="7" fill="#efe9f8"/>'
        # Nhóm thân + đầu thỏ nhấp nhô nhẹ khi đọc
        '<g class="rf-bunny-body">'
        # Hai tai thỏ (đồng bộ icon app)
        '<rect x="52" y="10" width="24" height="48" rx="12" fill="#ffffff" stroke="#e4d9f3" stroke-width="2.2"/>'
        '<rect x="58" y="18" width="12" height="30" rx="6" fill="#fae8f5"/>'
        '<rect x="104" y="14" width="24" height="44" rx="12" fill="#ffffff" stroke="#e4d9f3" stroke-width="2.2"/>'
        '<rect x="110" y="22" width="12" height="26" rx="6" fill="#fae8f5"/>'
        # Đầu + thân trắng
        '<path d="M46 66C46 44 62 34 90 34C118 34 134 44 134 66L138 128C138 138 128 142 90 142C52 142 42 138 42 128L46 66Z" fill="#ffffff" stroke="#e4d9f3" stroke-width="2.2"/>'
        # Má hồng
        '<ellipse cx="62" cy="75" rx="6.5" ry="3.8" fill="#f9d2ea"/>'
        '<ellipse cx="118" cy="75" rx="6.5" ry="3.8" fill="#f9d2ea"/>'
        # Mắt liếc trái-phải đọc báo
        '<g class="rf-bunny-eyes">'
        '<rect x="69" y="61" width="7" height="11" rx="3.5" fill="#4c1d3d"/>'
        '<rect x="104" y="61" width="7" height="11" rx="3.5" fill="#4c1d3d"/>'
        '</g>'
        # Miệng cười nhỏ
        '<path d="M84 74C84 79 96 79 96 74Z" fill="#e26b82"/>'
        # Khăn quàng cổ tím chấm tròn (y hệt icon)
        '<path d="M45 86C66 95 114 95 135 86L137 104C114 113 66 113 43 104Z" fill="#b77ce6"/>'
        '<circle cx="57" cy="96" r="4" fill="#d9b4f7"/>'
        '<circle cx="76" cy="100" r="4.5" fill="#d9b4f7"/>'
        '<circle cx="98" cy="100" r="4.5" fill="#d9b4f7"/>'
        '<circle cx="119" cy="96" r="4" fill="#d9b4f7"/>'
        '</g>'
        # Tờ báo mở ở giữa
        '<g class="rf-paper">'
        # Trang trái cố định
        '<path d="M36 96L90 103V140L36 133Z" fill="#fbf9fd" stroke="#cfc1e8" stroke-width="2" stroke-linejoin="round"/>'
        '<rect x="44" y="103" width="16" height="12" rx="2" fill="#e7ddf5"/>'
        '<line x1="64" y1="106" x2="83" y2="108" stroke="#c3b3df" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="64" y1="112" x2="83" y2="114" stroke="#d9cef0" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="44" y1="121" x2="83" y2="125" stroke="#d9cef0" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="44" y1="127" x2="77" y2="130" stroke="#e4dcf4" stroke-width="2.2" stroke-linecap="round"/>'
        # Trang phải cố định (nền sau khi lật)
        '<path d="M90 103L144 96V133L90 140Z" fill="#f7f4fb" stroke="#cfc1e8" stroke-width="2" stroke-linejoin="round"/>'
        f'<text x="117" y="109" text-anchor="middle" font-size="6.4" font-weight="800" fill="#5f4fb2" letter-spacing="0.04em">{masthead}</text>'
        '<line x1="97" y1="115" x2="136" y2="111" stroke="#c3b3df" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="97" y1="121" x2="136" y2="117" stroke="#d9cef0" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="97" y1="127" x2="128" y2="124" stroke="#e4dcf4" stroke-width="2.2" stroke-linecap="round"/>'
        # Lá báo đang lật liên tục từ phải sang trái quanh gáy x=90
        '<g class="rf-page-flip">'
        '<path d="M90 103L144 96V133L90 140Z" fill="#ffffff" stroke="#8962cb" stroke-width="2" stroke-linejoin="round"/>'
        '<line x1="98" y1="110" x2="135" y2="106" stroke="#8962cb" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="98" y1="117" x2="135" y2="113" stroke="#c3b3df" stroke-width="2.2" stroke-linecap="round"/>'
        '<line x1="98" y1="124" x2="130" y2="120" stroke="#d9cef0" stroke-width="2.2" stroke-linecap="round"/>'
        '</g>'
        # Gáy báo
        '<line x1="90" y1="103" x2="90" y2="140" stroke="#a695c9" stroke-width="1.8"/>'
        # Hai bàn tay thỏ cầm hai mép báo
        '<ellipse cx="38" cy="117" rx="9" ry="7.5" fill="#ffffff" stroke="#e4d9f3" stroke-width="2"/>'
        '<ellipse class="rf-paw-right" cx="142" cy="117" rx="9" ry="7.5" fill="#ffffff" stroke="#e4d9f3" stroke-width="2"/>'
        '</g>'
        '</svg>'
    )


@dataclass(frozen=True)
class Step:
    """Một bước xử lý: tên đầy đủ trong khung, tên ngắn cạnh vòng tròn, trọng số phần trăm."""

    name: str
    now: str
    weight: int


STEP_READ = Step("Đọc bài báo", "Đang đọc bài báo", 6)
STEP_FLOW1 = Step(
    "Phân tích tín hiệu ngữ nghĩa, NLI từng đoạn & thực thể NER", "Đang chạy Luồng 1", 24
)
STEP_RSS = Step("Tìm nguồn RSS", "Đang tìm nguồn", 10)
STEP_GEMINI = Step("Đối chiếu chéo với các nguồn báo bên ngoài", "Đang đối chiếu", 45)
STEP_HF = Step("Chạy HF Verifier", "Đang đối chiếu", 60)


def ring_html(kind: str, title: str, sub: str, percent: int = 0) -> str:
    """HTML của vòng tròn: `run` (đang chạy), `done` (xong) hoặc `fail` (có lỗi)."""
    if kind == "run":
        dash = _CIRC * percent / 100
        body = (
            '<defs><linearGradient id="rfRingG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#bf73d4"/><stop offset="1" stop-color="#4848ad"/></linearGradient></defs>'
            f'<circle cx="21" cy="21" r="{_R}" fill="#ffffff" stroke="#e4d9f3" stroke-width="4"/>'
            f'<circle cx="21" cy="21" r="{_R}" fill="none" stroke="url(#rfRingG)" stroke-width="4" stroke-linecap="round" stroke-dasharray="{dash:.1f} {_CIRC:.1f}" transform="rotate(-90 21 21)"/>'
            f'<text x="21" y="25" text-anchor="middle" font-size="11.4" font-weight="800" fill="#4848ad">{percent}%</text>'
        )
        role = f'role="progressbar" aria-label="Tiến độ xử lý" aria-valuemin="0" aria-valuemax="100" aria-valuenow="{percent}"'
    elif kind == "done":
        body = (
            f'<circle cx="21" cy="21" r="{_R}" fill="#e2f6ee" stroke="#18a37f" stroke-width="4"/>'
            '<path d="M14.5 21.5l4.6 4.6L28 16.6" fill="none" stroke="#0b7a58" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        role = 'role="status"'
    else:
        body = (
            f'<circle cx="21" cy="21" r="{_R}" fill="#fde7eb" stroke="#e2465f" stroke-width="4"/>'
            '<text x="21" y="27" text-anchor="middle" font-size="18" font-weight="800" fill="#b8213f">!</text>'
        )
        role = 'role="status"'
    return (
        f'<div class="rf-ring" {role}><span class="rf-ring-txt"><b>{html.escape(title)}</b>'
        f"<span>{html.escape(sub)}</span></span>"
        f'<svg viewBox="0 0 42 42" aria-hidden="true">{body}</svg></div>'
    )


@dataclass
class ProgressTracker:
    """Cập nhật cùng lúc vòng tròn trên đầu trang và khung các bước trong trang."""

    ring_slot: Any
    box_slot: Any
    steps: Sequence[Step]
    paper_name: str = "READIFINE NEWS"
    notes: list[str] = field(default_factory=list)
    _at: int = -1
    _pct: float = 0.0

    def set_paper(self, name: str) -> None:
        """Cập nhật tên tờ báo đang đọc hiển thị cùng chú thỏ."""
        clean = name.strip()
        if clean:
            self.paper_name = clean

    @property
    def percent(self) -> int:
        return min(99, round(self._pct))

    def _start_of(self, idx: int) -> float:
        total = sum(s.weight for s in self.steps)
        return 100 * sum(s.weight for s in self.steps[:idx]) / total

    def begin(self, step: Step) -> None:
        """Bắt đầu một bước; mọi bước đứng trước được tính là đã xong."""
        self._at = list(self.steps).index(step)
        end = self._start_of(self._at + 1)
        start = self._start_of(self._at)
        self._pct = start + (end - start) * 0.1
        self._draw()

    def note(self, message: str) -> None:
        """Nhận thông báo `on_step` từ pipeline: ghi lại và nhích phần trăm trong bước hiện tại."""
        self.notes.append(message)
        end = self._start_of(self._at + 1)
        self._pct += (end - self._pct) * 0.18
        self._draw(message)

    def finish(self, label: str | None = None) -> None:
        """Xong toàn bộ: vòng tròn xanh; khung các bước thu lại thành một dòng (nếu có `label`)."""
        self.ring_slot.markdown(ring_html("done", "Đã xử lý xong", "100%"), unsafe_allow_html=True)
        if label is None:
            self.box_slot.empty()
            return
        with self.box_slot.status(label, state="complete", expanded=False) as box:
            for message in self.notes:
                box.write(message)

    def fail(self) -> None:
        """Có lỗi ở một luồng: báo ở vòng tròn, chi tiết lỗi hiện trong trang."""
        self.ring_slot.markdown(
            ring_html("fail", "Có lỗi khi xử lý", "Xem chi tiết bên dưới"), unsafe_allow_html=True
        )
        self.box_slot.empty()

    def _draw(self, message: str = "") -> None:
        step = self.steps[self._at]
        self.ring_slot.markdown(
            ring_html("run", step.now, f"Bước {self._at + 1}/{len(self.steps)}", self.percent),
            unsafe_allow_html=True,
        )
        rows = []
        for i, s in enumerate(self.steps):
            if i < self._at:
                cls, dot, tail = "rf-run-ok", f'<span class="rf-run-dot">{_CHECK}</span>', "Xong"
            elif i == self._at:
                cls, dot, tail = (
                    "rf-run-now",
                    '<span class="rf-run-dot rf-spin"></span>',
                    "Đang chạy",
                )
            else:
                cls, dot, tail = "rf-run-wait", '<span class="rf-run-dot"></span>', "Chờ"
            sub = f"<small>{html.escape(message)}</small>" if i == self._at and message else ""
            rows.append(
                f'<div class="rf-run-step {cls}">{dot}<span>{html.escape(s.name)}{sub}</span><em>{tail}</em></div>'
            )
        self.box_slot.markdown(
            '<div class="rf-run rf-run-white" aria-live="polite">'
            '<div class="rf-run-stage">'
            f"{bunny_reading_svg(self.paper_name)}"
            '<div class="rf-run-paper-name">'
            f"<b>{html.escape(self.paper_name)}</b>"
            f"<span>{html.escape(step.now)}… {self.percent}%</span>"
            "</div>"
            "</div>"
            f'<div class="rf-run-body"><div class="rf-run-bar"><i style="width:{self.percent}%"></i></div>{"".join(rows)}</div></div>',
            unsafe_allow_html=True,
        )
