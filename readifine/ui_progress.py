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

_R = 17
_CIRC = 2 * math.pi * _R
_CHECK = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'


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
    notes: list[str] = field(default_factory=list)
    _at: int = -1
    _pct: float = 0.0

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
            '<div class="rf-run" aria-live="polite">'
            f'<div class="rf-run-head"><span class="rf-spin"></span>{html.escape(step.now)}...</div>'
            f'<div class="rf-run-body"><div class="rf-run-bar"><i style="width:{self.percent}%"></i></div>{"".join(rows)}</div></div>',
            unsafe_allow_html=True,
        )
