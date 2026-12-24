# ruff: noqa: E501
"""Các thành phần giao diện & biểu đồ trực quan khoa học / ngữ nghĩa cho Readifine."""

from __future__ import annotations

import html
import math
from collections import Counter
from urllib.parse import urlparse

import altair as alt
import pandas as pd
import streamlit as st

from readifine.landing import get_app_icon_data_uri
from readifine.logic_check.diagnostics import ArticleDiagnostics
from readifine.logic_check.scorer import _SIGNAL_WEIGHTS
from readifine.logic_check.text_representation import TextRepresentationReport
from readifine.schemas import Article, ClaimVerdict, CrossCheckReport, LogicReport, Signal

WORKBENCH_CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap">
<style>
html, body, [class*="css"] {
  font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
}
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse 90% 340px at 50% -80px, rgba(164, 198, 255, 0.42) 0%, rgba(235, 243, 255, 0) 75%),
    linear-gradient(180deg, #eef4ff 0%, #f8fbff 240px, #ffffff 520px);
}
.rf-wb-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 14px;
  padding: 18px 24px;
  border-radius: 22px;
  background: linear-gradient(135deg, rgba(255,255,255,0.86) 0%, rgba(236,244,255,0.72) 100%);
  backdrop-filter: blur(18px) saturate(180%);
  -webkit-backdrop-filter: blur(18px) saturate(180%);
  border: 1px solid rgba(206, 224, 255, 0.95);
  box-shadow: inset 0 1px 1px rgba(255,255,255,0.98), 0 14px 32px -16px rgba(29, 78, 216, 0.16);
  margin-bottom: 16px;
}
.rf-wb-title {
  font-size: 24px;
  font-weight: 800;
  letter-spacing: -0.025em;
  color: #0b132b;
  margin: 0 0 3px;
}
.rf-wb-sub {
  font-size: 13.5px;
  color: #52607a;
  margin: 0;
}
.rf-wb-badges {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.rf-wb-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 11px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(191, 213, 255, 0.9);
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  font-weight: 600;
  color: #4c1d95;
}
/* Article Header Card */
.rf-art-card {
  padding: 20px 24px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.94);
  border: 1px solid #e2ecff;
  box-shadow: 0 12px 28px -18px rgba(15, 23, 42, 0.1);
  margin: 12px 0 16px;
}
.rf-art-kicker {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 8px;
  font-size: 12px;
  font-weight: 700;
  color: #7c3aed;
}
.rf-art-headline {
  font-size: 22px;
  font-weight: 800;
  line-height: 1.3;
  letter-spacing: -0.02em;
  color: #0b132b;
  margin: 0 0 8px;
}
/* 4 KPI Cards */
.rf-kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}
.rf-kpi-card {
  padding: 16px 18px;
  border-radius: 18px;
  background: linear-gradient(145deg, rgba(255,255,255,0.96) 0%, rgba(243,247,255,0.88) 100%);
  border: 1px solid #ede9fe;
  box-shadow: inset 0 1px 0 #ffffff, 0 10px 24px -16px rgba(29, 78, 216, 0.16);
}
.rf-kpi-label {
  font-size: 11.5px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: #64748b;
  margin-bottom: 6px;
}
.rf-kpi-val {
  font-size: 25px;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: #0b132b;
  line-height: 1.15;
  margin-bottom: 4px;
}
.rf-kpi-note {
  font-size: 12px;
  font-weight: 600;
  color: #52607a;
}
/* Flow Section Headers */
.rf-flow-box {
  padding: 18px 20px;
  border-radius: 20px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  box-shadow: 0 12px 30px -18px rgba(15, 23, 42, 0.08);
  margin-bottom: 14px;
}
.rf-flow-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
.rf-flow-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 11px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 800;
  letter-spacing: 0.02em;
}
/* Signal Progress Cards */
.rf-sig-card {
  padding: 13px 15px;
  border-radius: 14px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  margin-bottom: 10px;
}
.rf-sig-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 7px;
}
.rf-sig-name {
  font-size: 13.5px;
  font-weight: 800;
  color: #0f172a;
}
.rf-sig-meta {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11.5px;
  font-weight: 700;
}
.rf-sig-track {
  width: 100%;
  height: 7px;
  border-radius: 999px;
  background: #e2e8f0;
  overflow: hidden;
  margin-bottom: 7px;
}
.rf-sig-fill {
  height: 100%;
  border-radius: 999px;
}
.rf-sig-exp {
  font-size: 12.5px;
  line-height: 1.5;
  color: #475569;
}
/* Claim Verdict Cards */
.rf-claim-card {
  padding: 14px 16px;
  border-radius: 15px;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-left-width: 5px;
  box-shadow: 0 6px 18px -12px rgba(15, 23, 42, 0.08);
  margin-bottom: 11px;
}
.rf-claim-supported { border-left-color: #10b981; background: linear-gradient(90deg, rgba(236,253,245,0.55) 0%, #ffffff 35%); }
.rf-claim-contradicted { border-left-color: #ef4444; background: linear-gradient(90deg, rgba(254,242,242,0.65) 0%, #ffffff 35%); }
.rf-claim-not_mentioned { border-left-color: #94a3b8; background: linear-gradient(90deg, rgba(241,245,249,0.7) 0%, #ffffff 35%); }
.rf-claim-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}
.rf-verdict-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 800;
}
.rf-vp-supported { background: #d1fae5; color: #065f46; }
.rf-vp-contradicted { background: #fee2e2; color: #991b1b; }
.rf-vp-not_mentioned { background: #e2e8f0; color: #334155; }
.rf-claim-text {
  font-size: 14px;
  font-weight: 700;
  line-height: 1.48;
  color: #0f172a;
  margin-bottom: 6px;
}
.rf-claim-ev {
  font-size: 12.8px;
  line-height: 1.52;
  color: #475569;
  padding: 8px 11px;
  border-radius: 10px;
  background: rgba(248, 250, 252, 0.92);
  border: 1px solid #eef2f7;
}
.rf-src-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}
.rf-src-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 9px;
  border-radius: 999px;
  background: #f5f3ff;
  border: 1px solid #ddd6fe;
  color: #7c3aed !important;
  font-family: 'JetBrains Mono', monospace;
  font-size: 11px;
  font-weight: 600;
  text-decoration: none !important;
}
.rf-src-chip:hover {
  background: #dbeafe;
}
/* Annotated Semantic Text Box */
.rf-annot-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 12px;
}
.rf-annot-box {
  padding: 20px 22px;
  border-radius: 18px;
  background: #ffffff;
  border: 1px solid #ede9fe;
  box-shadow: inset 0 1px 0 #ffffff, 0 10px 26px -18px rgba(15, 23, 42, 0.1);
  font-size: 14.8px;
  line-height: 1.92;
  color: #1e293b;
}
.rf-tok {
  display: inline-flex;
  align-items: baseline;
  gap: 4px;
  padding: 1px 7px;
  border-radius: 6px;
  font-weight: 700;
  margin: 0 1px;
}
.rf-tok-tag {
  font-family: 'JetBrains Mono', monospace;
  font-size: 9.5px;
  font-weight: 800;
  opacity: 0.78;
  letter-spacing: 0.02em;
}
.rf-tok-per { background: #eef2ff; color: #3730a3; border: 1px solid #c7d2fe; }
.rf-tok-org { background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }
.rf-tok-loc { background: #f5f3ff; color: #5b21b6; border: 1px solid #ddd6fe; }
.rf-tok-num { background: #fef3c7; color: #92400e; font-family: 'JetBrains Mono', monospace; font-size: 13px; }
.rf-tok-attr { background: #f5f3ff; color: #6d28d9; border-bottom: 2px dashed #8b5cf6; border-radius: 4px 4px 0 0; }
.rf-tok-alert { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
.rf-tok-more { color: #64748b; font-style: italic; font-size: 13px; }
@media (max-width: 900px) {
  .rf-kpi-grid { grid-template-columns: 1fr 1fr; }
}
</style>
"""

VERDICT_META = {
    "supported": ("✅ Được xác nhận", "rf-claim-supported", "rf-vp-supported"),
    "contradicted": ("❌ Mâu thuẫn", "rf-claim-contradicted", "rf-vp-contradicted"),
    "not_mentioned": ("➖ Chưa đề cập", "rf-claim-not_mentioned", "rf-vp-not_mentioned"),
}


def _compact_html(raw: str) -> str:
    """Xóa thụt đầu dòng >= 4 khoảng trắng để Streamlit Markdown không sinh `<pre><code>`."""
    return "\n".join(line.strip() for line in raw.splitlines() if line.strip())


def _score_color(score: float | None) -> str:
    if score is None:
        return "#94a3b8"
    if score >= 0.70:
        return "#10b981"
    if score >= 0.45:
        return "#f59e0b"
    return "#ef4444"


def _domain_label(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    return host or "nguồn"


def render_workbench_header(nli_model: str, ner_model: str, gemini_model: str, has_key: bool) -> None:
    st.markdown(_compact_html(WORKBENCH_CSS), unsafe_allow_html=True)
    nli_short = nli_model.split("/")[-1][:28]
    ner_short = ner_model.split("/")[-1][:26]
    gem_txt = gemini_model if has_key else "RSS + HF Offline"
    banner = f"""
    <div class="rf-wb-banner">
      <div>
        <div class="rf-wb-title"><img src="{get_app_icon_data_uri()}" style="width:30px;height:30px;border-radius:8px;vertical-align:middle;margin-right:8px;"/>Readifine Scientific NLP Workbench</div>
        <p class="rf-wb-sub">Phân tích tín hiệu ngữ nghĩa nội tại (NLI · NER · Stylometry) &amp; xác thực chéo đa nguồn báo chí</p>
      </div>
      <div class="rf-wb-badges">
        <span class="rf-wb-chip">NLI · {html.escape(nli_short)}</span>
        <span class="rf-wb-chip">NER · {html.escape(ner_short)}</span>
        <span class="rf-wb-chip">Verify · {html.escape(gem_txt)}</span>
      </div>
    </div>
    """
    st.markdown(_compact_html(banner), unsafe_allow_html=True)


def render_article_and_kpi_strip(
    article: Article,
    logic_report: LogicReport | None,
    cross_report: CrossCheckReport | None,
    diagnostics: ArticleDiagnostics,
) -> None:
    src = html.escape(article.source or "Nguồn văn bản")
    pub = f"<span>· 📅 {html.escape(article.published)}</span>" if article.published else ""
    orig_link = (
        f'<a href="{html.escape(article.url)}" target="_blank" style="color:#7c3aed;text-decoration:none;">Mở bài gốc ↗</a>'
        if article.url
        else ""
    )

    cred = logic_report.credibility_score if logic_report else None
    cred_txt = f"{cred * 100:.0f} / 100" if cred is not None else "N/A"
    cred_color = _score_color(cred)
    if cred is None:
        cred_tier = "Đang chờ tính toán"
    elif cred >= 0.70:
        cred_tier = "Tín hiệu trình bày cao"
    elif cred >= 0.45:
        cred_tier = "Tín hiệu trung bình"
    else:
        cred_tier = "Tín hiệu thấp — cẩn trọng"

    if cross_report and cross_report.verdicts:
        n_sup = sum(1 for v in cross_report.verdicts if v.verdict == "supported")
        n_con = sum(1 for v in cross_report.verdicts if v.verdict == "contradicted")
        n_tot = len(cross_report.verdicts)
        cross_val = f"{n_sup}/{n_tot} khớp"
        cross_note = (
            f"⚠️ {n_con} mâu thuẫn · {len(cross_report.sources)} nguồn báo"
            if n_con > 0
            else f"0 mâu thuẫn · {len(cross_report.sources)} nguồn báo"
        )
        cross_color = "#ef4444" if n_con > 0 else ("#10b981" if n_sup > 0 else "#475569")
    else:
        cross_val = "Chưa chạy"
        cross_note = "Cấu hình key hoặc bật HF Verifier"
        cross_color = "#64748b"

    ent_counts = Counter(e.group for e in diagnostics.entities)
    ent_total = len(diagnostics.entities)
    st_stats = diagnostics.stylometry

    block = f"""
    <div class="rf-art-card">
      <div class="rf-art-kicker">
        <span>📰 {src}</span>
        {pub}
        <span>· 📝 {st_stats.word_count} từ ({st_stats.sentence_count} câu)</span>
        {orig_link}
      </div>
      <h2 class="rf-art-headline">{html.escape(article.title)}</h2>
    </div>
    <div class="rf-kpi-grid">
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">Điểm Tín Hiệu Nội Tại</div>
        <div class="rf-kpi-val" style="color:{cred_color}">{cred_txt}</div>
        <div class="rf-kpi-note">{cred_tier}</div>
      </div>
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">Xác Thực Đa Nguồn (Luồng 2)</div>
        <div class="rf-kpi-val" style="color:{cross_color}">{cross_val}</div>
        <div class="rf-kpi-note">{cross_note}</div>
      </div>
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">Thực Thể Định Danh (NER)</div>
        <div class="rf-kpi-val">{ent_total} thực thể</div>
        <div class="rf-kpi-note">{ent_counts.get('PER', 0)} PER · {ent_counts.get('ORG', 0)} ORG · {ent_counts.get('LOC', 0)} LOC</div>
      </div>
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">Chỉ Số Stylometry</div>
        <div class="rf-kpi-val">TTR {st_stats.type_token_ratio:.2f}</div>
        <div class="rf-kpi-note">{st_stats.avg_sentence_len} từ/câu · {st_stats.attribution_count} cụm dẫn nguồn</div>
      </div>
    </div>
    """
    st.markdown(_compact_html(block), unsafe_allow_html=True)


def render_gauge_and_signals(logic_report: LogicReport) -> None:
    """Hiển thị đồng hồ vòng cung SVG + các thanh tiến độ tín hiệu có trọng số cho Luồng 1."""
    score = logic_report.credibility_score
    pct = 0.0 if score is None else max(0.0, min(1.0, score))
    color = _score_color(score)
    radius = 46
    circumference = 2 * math.pi * radius
    dash = circumference * pct
    gap = circumference - dash
    disp = f"{pct * 100:.0f}" if score is not None else "--"

    cards_html: list[str] = []
    for sig in logic_report.signals:
        sc = sig.score
        w = _SIGNAL_WEIGHTS.get(sig.name, 0.25)
        bar_w = int(round((sc or 0.0) * 100))
        bar_col = _score_color(sc)
        sc_txt = f"{sc:.2f}" if sc is not None else "N/A"
        cards_html.append(
            f"""
            <div class="rf-sig-card">
              <div class="rf-sig-top">
                <span class="rf-sig-name">{html.escape(sig.name)}</span>
                <span class="rf-sig-meta">
                  <span style="color:#64748b">w={w:.2f}</span>
                  <span style="color:{bar_col}">{sc_txt}</span>
                </span>
              </div>
              <div class="rf-sig-track">
                <div class="rf-sig-fill" style="width:{bar_w}%;background:{bar_col}"></div>
              </div>
              <div class="rf-sig-exp">{html.escape(sig.explanation)}</div>
            </div>
            """
        )

    full_html = f"""
    <div class="rf-flow-box">
      <div class="rf-flow-head">
        <span class="rf-flow-tag" style="background:#f5f3ff;color:#7c3aed;">🧠 LUỒNG 1 · TÍN HIỆU LOGIC NỘI TẠI</span>
        <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:#64748b;">Local HF Pipeline</span>
      </div>
      <div style="display:flex;align-items:center;gap:18px;padding:8px 4px 16px;">
        <svg width="112" height="112" viewBox="0 0 112 112" style="flex-shrink:0;">
          <circle cx="56" cy="56" r="{radius}" fill="none" stroke="#e2e8f0" stroke-width="10"/>
          <circle cx="56" cy="56" r="{radius}" fill="none" stroke="{color}" stroke-width="10"
            stroke-linecap="round" stroke-dasharray="{dash:.1f} {gap:.1f}"
            transform="rotate(-90 56 56)"/>
          <text x="56" y="54" text-anchor="middle" fill="#0b132b" font-size="24" font-weight="800">{disp}</text>
          <text x="56" y="71" text-anchor="middle" fill="#64748b" font-size="10" font-weight="700">/ 100</text>
        </svg>
        <div style="font-size:13.3px;line-height:1.58;color:#334155;">
          {html.escape(logic_report.summary)}
        </div>
      </div>
      {"".join(cards_html)}
    </div>
    """
    st.markdown(_compact_html(full_html), unsafe_allow_html=True)


def render_verdict_cards(verdicts: list[ClaimVerdict]) -> None:
    """Hiển thị từng nhận định thành thẻ màu dễ phân biệt kèm trích dẫn & chip tên miền báo."""
    if not verdicts:
        st.caption("Chưa có nhận định nào để hiển thị.")
        return

    blocks: list[str] = []
    for idx, v in enumerate(verdicts, start=1):
        label, card_cls, pill_cls = VERDICT_META.get(
            v.verdict, (v.verdict, "rf-claim-not_mentioned", "rf-vp-not_mentioned")
        )
        chips = "".join(
            f'<a class="rf-src-chip" href="{html.escape(u)}" target="_blank">{html.escape(_domain_label(u))} ↗</a>'
            for u in v.source_urls
        )
        chips_wrap = f'<div class="rf-src-chips">{chips}</div>' if chips else ""
        blocks.append(
            f"""
            <div class="rf-claim-card {card_cls}">
              <div class="rf-claim-head">
                <span style="font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;color:#64748b;">CLAIM #{idx:02d}</span>
                <span class="rf-verdict-pill {pill_cls}">{label}</span>
              </div>
              <div class="rf-claim-text">{html.escape(v.claim)}</div>
              <div class="rf-claim-ev"><strong>Bằng chứng:</strong> {html.escape(v.evidence)}</div>
              {chips_wrap}
            </div>
            """
        )
    st.markdown(_compact_html("".join(blocks)), unsafe_allow_html=True)


def render_radar_svg(signals: list[Signal]) -> None:
    """Vẽ biểu đồ Radar đa trục bằng SVG thuần (sắc nét, không cần thư viện ngoài)."""
    valid = [s for s in signals if s.score is not None]
    if len(valid) < 3:
        st.caption("Cần ít nhất 3 tín hiệu hợp lệ để dựng biểu đồ Radar.")
        return

    cx, cy, max_r = 225.0, 152.0, 86.0
    n = len(valid)
    short_names = {
        "Nhất quán tiêu đề ↔ nội dung": "NLI Tiêu đề",
        "Dẫn nguồn & thực thể": "NER & Nguồn",
        "Ngôn ngữ trung tính": "Trung tính",
        "Số liệu & mốc thời gian": "Số liệu",
        "Phân loại độ tin cậy (ReINTEL)": "ReINTEL ML",
    }

    rings_svg: list[str] = []
    for level in (0.25, 0.50, 0.75, 1.00):
        r = max_r * level
        pts = []
        for i in range(n):
            ang = -math.pi / 2 + (2 * math.pi * i / n)
            pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
        rings_svg.append(
            f'<polygon points="{" ".join(pts)}" fill="none" stroke="#ede9fe" stroke-width="1"/>'
        )

    spokes_svg: list[str] = []
    data_pts: list[str] = []
    dots_svg: list[str] = []
    labels_svg: list[str] = []

    for i, sig in enumerate(valid):
        ang = -math.pi / 2 + (2 * math.pi * i / n)
        x_end = cx + max_r * math.cos(ang)
        y_end = cy + max_r * math.sin(ang)
        spokes_svg.append(
            f'<line x1="{cx}" y1="{cy}" x2="{x_end:.1f}" y2="{y_end:.1f}" stroke="#cbd5e1" stroke-dasharray="3 3" stroke-width="1"/>'
        )

        sc = float(sig.score or 0.0)
        rx = cx + (max_r * sc) * math.cos(ang)
        ry = cy + (max_r * sc) * math.sin(ang)
        data_pts.append(f"{rx:.1f},{ry:.1f}")
        dots_svg.append(
            f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="4.5" fill="#7c3aed" stroke="#ffffff" stroke-width="2"/>'
        )

        lx = cx + (max_r + 28) * math.cos(ang)
        ly = cy + (max_r + 22) * math.sin(ang)
        anchor = "middle"
        if math.cos(ang) > 0.25:
            anchor = "start"
        elif math.cos(ang) < -0.25:
            anchor = "end"
        lbl = html.escape(short_names.get(sig.name, sig.name[:16]))
        labels_svg.append(
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" fill="#0f172a" font-size="11.5" font-weight="700">{lbl} ({sc:.2f})</text>'
        )

    svg = f"""
    <div style="background:#ffffff;border:1px solid #e2ecff;border-radius:18px;padding:16px;text-align:center;">
      <div style="font-size:14px;font-weight:800;color:#0b132b;margin-bottom:4px;">Biểu đồ Radar Đa Chiều Tín Hiệu Tin Cậy</div>
      <div style="font-size:11.5px;color:#64748b;margin-bottom:6px;">Diện tích càng rộng &amp; cân đối → bài báo càng hội tụ đủ chuẩn mực trình bày</div>
      <svg viewBox="0 0 450 305" width="100%" height="285">
        {"".join(rings_svg)}
        {"".join(spokes_svg)}
        <polygon points="{" ".join(data_pts)}" fill="rgba(124, 58, 237, 0.18)" stroke="#7c3aed" stroke-width="2.4"/>
        {"".join(dots_svg)}
        {"".join(labels_svg)}
      </svg>
    </div>
    """
    st.markdown(_compact_html(svg), unsafe_allow_html=True)


def render_weighted_contribution_chart(signals: list[Signal]) -> None:
    """Biểu đồ Altair so sánh mức đóng góp trọng số đạt được so với trần tối đa của từng tiêu chí."""
    st.markdown("**Đóng góp trọng số của từng tiêu chí vào Điểm Tín Hiệu Tin Cậy**")
    rows = []
    for s in signals:
        w = _SIGNAL_WEIGHTS.get(s.name, 0.25)
        sc = float(s.score or 0.0)
        rows.append(
            {
                "Tiêu chí": s.name,
                "Trọng số tối đa": round(w * 100, 1),
                "Điểm đóng góp": round(w * sc * 100, 1),
                "Điểm gốc (0-1)": round(sc, 2),
                "Giải thích": s.explanation,
            }
        )
    df = pd.DataFrame(rows)
    base = alt.Chart(df).encode(
        y=alt.Y("Tiêu chí:N", sort="-x", title=None, axis=alt.Axis(labelLimit=230))
    )
    bg = base.mark_bar(color="#e2e8f0", cornerRadiusEnd=6, height=22).encode(
        x=alt.X("Trọng số tối đa:Q", title="Điểm đóng góp có trọng số (thang 100)")
    )
    fg = base.mark_bar(color="#2563eb", cornerRadiusEnd=6, height=22).encode(
        x="Điểm đóng góp:Q",
        tooltip=["Tiêu chí", "Điểm gốc (0-1)", "Điểm đóng góp", "Trọng số tối đa", "Giải thích"],
    )
    chart = (
        (bg + fg)
        .properties(height=alt.Step(46), padding={"top": 10, "bottom": 16, "left": 8, "right": 16})
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)


def render_paragraph_nli_chart(diagnostics: ArticleDiagnostics) -> None:
    """Biểu đồ xác suất NLI 3 lớp (`Entailment / Neutral / Contradiction`) theo từng đoạn văn."""
    st.markdown("**Giải phẫu Suy luận Ngôn ngữ Tự nhiên (NLI): Đoạn văn nào trong bài chứng minh Tiêu đề?**")
    if not diagnostics.paragraphs_nli:
        st.info("Không đủ đoạn văn để vẽ biểu đồ phân rã NLI theo đoạn.")
        return

    long_rows = []
    for row in diagnostics.paragraphs_nli:
        for cls_name, val in [
            ("Entailment (Ủng hộ)", row.entailment),
            ("Neutral (Trung lập)", row.neutral),
            ("Contradiction (Mâu thuẫn)", row.contradiction),
        ]:
            long_rows.append(
                {
                    "Đoạn": row.label,
                    "Thứ tự": row.index,
                    "Quan hệ ngữ nghĩa": cls_name,
                    "Xác suất": round(val, 4),
                    "Số từ": row.word_count,
                    "Trích đoạn": row.preview,
                }
            )

    df = pd.DataFrame(long_rows)
    ordered_labels = [r.label for r in diagnostics.paragraphs_nli]
    color_scale = alt.Scale(
        domain=[
            "Entailment (Ủng hộ)",
            "Neutral (Trung lập)",
            "Contradiction (Mâu thuẫn)",
        ],
        range=["#10b981", "#94a3b8", "#ef4444"],
    )
    chart = (
        alt.Chart(df)
        .mark_bar(cornerRadius=3, height=24)
        .encode(
            y=alt.Y("Đoạn:N", sort=ordered_labels, title=None),
            x=alt.X(
                "Xác suất:Q",
                stack="normalize",
                axis=alt.Axis(format="%"),
                title="Phân bố xác suất NLI 3 lớp (mDeBERTa-v3)",
            ),
            color=alt.Color(
                "Quan hệ ngữ nghĩa:N",
                scale=color_scale,
                legend=alt.Legend(orient="top", title=None, labelLimit=240),
            ),
            tooltip=["Đoạn", "Quan hệ ngữ nghĩa", alt.Tooltip("Xác suất:Q", format=".1%"), "Số từ", "Trích đoạn"],
        )
        .properties(height=alt.Step(44), padding={"top": 8, "bottom": 18, "left": 8, "right": 18})
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)


def render_cross_check_charts(cross_report: CrossCheckReport | None) -> None:
    """Biểu đồ phân bố phán định Luồng 2 & Ma trận Nhận định × Nguồn báo."""
    if cross_report is None or not cross_report.verdicts:
        st.info("Chạy Luồng 2 (Gemini hoặc HF Verifier) để xem biểu đồ phân bố xác thực & ma trận nguồn báo.")
        return

    c1, c2 = st.columns([1, 1.4], gap="large")
    with c1:
        st.markdown("**Tỷ lệ Phán định Nhận định (Luồng 2)**")
        label_map = {
            "supported": "Được xác nhận",
            "contradicted": "Mâu thuẫn",
            "not_mentioned": "Chưa đề cập",
        }
        counts = Counter(label_map.get(v.verdict, v.verdict) for v in cross_report.verdicts)
        df_v = pd.DataFrame(
            [{"Phán định": k, "Số nhận định": counts.get(k, 0)} for k in ("Được xác nhận", "Mâu thuẫn", "Chưa đề cập")]
        )
        donut = (
            alt.Chart(df_v)
            .mark_arc(innerRadius=50, outerRadius=86)
            .encode(
                theta=alt.Theta("Số nhận định:Q"),
                color=alt.Color(
                    "Phán định:N",
                    scale=alt.Scale(
                        domain=["Được xác nhận", "Mâu thuẫn", "Chưa đề cập"],
                        range=["#10b981", "#ef4444", "#94a3b8"],
                    ),
                    legend=alt.Legend(orient="bottom", title=None, columns=2, labelLimit=180),
                ),
                tooltip=["Phán định", "Số nhận định"],
            )
            .properties(height=240, padding={"top": 12, "bottom": 12, "left": 12, "right": 12})
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(donut, use_container_width=True)

    with c2:
        st.markdown("**Ma trận Đối chiếu Nhận định × Cơ quan Báo chí**")
        all_domains = list(
            dict.fromkeys(
                _domain_label(s.url)
                for s in cross_report.sources
                if s.url
            )
        )
        if not all_domains:
            all_domains = list(
                dict.fromkeys(
                    _domain_label(u)
                    for v in cross_report.verdicts
                    for u in v.source_urls
                )
            )

        if not all_domains:
            st.caption("Các nhận định hiện chưa gắn URL nguồn riêng lẻ để dựng ma trận chéo.")
            return

        matrix_rows = []
        claim_order = [f"Claim #{i:02d}" for i in range(1, len(cross_report.verdicts) + 1)]
        for idx, v in enumerate(cross_report.verdicts, start=1):
            cited_domains = {_domain_label(u) for u in v.source_urls}
            for dom in all_domains:
                if dom in cited_domains:
                    status = (
                        "Xác nhận"
                        if v.verdict == "supported"
                        else ("Mâu thuẫn" if v.verdict == "contradicted" else "Liên quan")
                    )
                else:
                    status = "Chưa trích"
                matrix_rows.append(
                    {
                        "Nhận định": f"Claim #{idx:02d}",
                        "Nguồn báo": dom,
                        "Trạng thái": status,
                        "Nội dung nhận định": v.claim,
                        "Bằng chứng": v.evidence,
                    }
                )
        df_m = pd.DataFrame(matrix_rows)
        heat = (
            alt.Chart(df_m)
            .mark_rect(cornerRadius=5, stroke="#ffffff", strokeWidth=2)
            .encode(
                x=alt.X(
                    "Nguồn báo:N",
                    title=None,
                    axis=alt.Axis(labelAngle=-22, labelLimit=160, labelOverlap=False),
                ),
                y=alt.Y("Nhận định:N", sort=claim_order, title=None),
                color=alt.Color(
                    "Trạng thái:N",
                    scale=alt.Scale(
                        domain=["Xác nhận", "Mâu thuẫn", "Liên quan", "Chưa trích"],
                        range=["#10b981", "#ef4444", "#3b82f6", "#f1f5f9"],
                    ),
                    legend=alt.Legend(orient="top", title=None, labelLimit=160),
                ),
                tooltip=["Nhận định", "Nguồn báo", "Trạng thái", "Nội dung nhận định", "Bằng chứng"],
            )
            .properties(height=alt.Step(36), padding={"top": 8, "bottom": 16, "left": 8, "right": 16})
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(heat, use_container_width=True)


def render_semantic_anatomy_tab(
    diagnostics: ArticleDiagnostics,
    nli_model: str,
    ner_model: str,
    reintel_model: str,
) -> None:
    """Tab 3: Văn bản tô màu thực thể NER & tín hiệu ngữ nghĩa + biểu đồ thực thể + stylometry."""
    st.markdown(
        _compact_html(
            f"""
            <div class="rf-annot-legend">
              <span class="rf-tok rf-tok-per">Người<span class="rf-tok-tag">PER</span></span>
              <span class="rf-tok rf-tok-org">Tổ chức / Cơ quan<span class="rf-tok-tag">ORG</span></span>
              <span class="rf-tok rf-tok-loc">Địa điểm<span class="rf-tok-tag">LOC</span></span>
              <span class="rf-tok rf-tok-attr">Cụm từ dẫn nguồn</span>
              <span class="rf-tok rf-tok-num">123 · Số liệu / Mốc thời gian</span>
              <span class="rf-tok rf-tok-alert">Từ cảm thán / Giật tít</span>
            </div>
            <div class="rf-annot-box">{diagnostics.annotated_html}</div>
            """
        ),
        unsafe_allow_html=True,
    )

    st.write("")
    col_e, col_s = st.columns([1.15, 1], gap="large")

    with col_e:
        st.subheader("🏷️ Phân bố Thực thể Định danh (ELECTRA NER)")
        if not diagnostics.entities:
            st.caption("Không phát hiện thực thể PER / ORG / LOC nào trong đoạn văn bản đầu.")
        else:
            agg: dict[tuple[str, str], list[float]] = {}
            for e in diagnostics.entities:
                key = (e.text, e.group)
                agg.setdefault(key, []).append(e.score)
            ent_rows = [
                {
                    "Thực thể": txt,
                    "Loại": grp,
                    "Tần suất": len(scores),
                    "Độ tự tin TB": round(sum(scores) / len(scores), 3),
                }
                for (txt, grp), scores in agg.items()
            ]
            ent_df = pd.DataFrame(ent_rows).sort_values(
                ["Tần suất", "Độ tự tin TB"], ascending=[False, False]
            ).head(12)
            bar = (
                alt.Chart(ent_df)
                .mark_bar(cornerRadiusEnd=5, height=18)
                .encode(
                    y=alt.Y("Thực thể:N", sort="-x", title=None, axis=alt.Axis(labelLimit=210)),
                    x=alt.X("Tần suất:Q", title="Số lần xuất hiện trong bài"),
                    color=alt.Color(
                        "Loại:N",
                        scale=alt.Scale(
                            domain=["PER", "ORG", "LOC"],
                            range=["#7c3aed", "#059669", "#0284c7"],
                        ),
                        legend=alt.Legend(orient="top", title=None),
                    ),
                    tooltip=["Thực thể", "Loại", "Tần suất", "Độ tự tin TB"],
                )
                .properties(height=alt.Step(30), padding={"top": 8, "bottom": 16, "left": 8, "right": 16})
                .configure_view(strokeWidth=0)
            )
            st.altair_chart(bar, use_container_width=True)

    with col_s:
        st.subheader("📐 Chỉ số Stylometry & Cấu hình Kỹ thuật NLP")
        st_m = diagnostics.stylometry
        spec_items = [
            ("Cấu trúc văn bản", f"{st_m.word_count} từ · {st_m.sentence_count} câu · {st_m.paragraph_count} đoạn"),
            ("Độ dài câu TB", f"{st_m.avg_sentence_len} từ / câu"),
            ("Đa dạng từ vựng (TTR)", f"{st_m.type_token_ratio:.3f}"),
            ("Mật độ thực thể NER", f"{st_m.entity_density_per_100w:.2f} / 100 từ"),
            ("Mật độ lượng hóa số liệu", f"{st_m.number_density_per_100w:.2f} / 100 từ"),
            ("Cụm từ dẫn nguồn", f"{st_m.attribution_count} cụm"),
            ("Cảm thán & IN HOA", f"{st_m.exclamation_count} dấu '!' · {st_m.uppercase_word_count} từ HOA"),
            ("Từ khóa giật tít", ", ".join(st_m.sensational_hits) if st_m.sensational_hits else "Không có (0)"),
        ]
        cells_html = "".join(
            f'<div style="padding:10px 12px;border-radius:12px;background:#f8fafc;border:1px solid #e2e8f0;">'
            f'<div style="font-size:11px;font-weight:700;color:#64748b;margin-bottom:3px;">{html.escape(k)}</div>'
            f'<div style="font-size:13.5px;font-weight:800;color:#0f172a;word-break:break-word;">{html.escape(val)}</div>'
            f"</div>"
            for k, val in spec_items
        )
        st.markdown(
            _compact_html(
                f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-bottom:14px;">{cells_html}</div>'
            ),
            unsafe_allow_html=True,
        )

        st.latex(r"S_{\text{cred}} = \frac{\sum_{i=1}^{K} w_i \cdot s_i}{\sum_{i=1}^{K} w_i}, \quad s_i \in [0, 1]")
        st.caption(
            f"**Encoder NLI:** `{nli_model}` (`max_length=384`, paragraph-window pooling) · "
            f"**Encoder NER:** `{ner_model}` (`aggregation_strategy='simple'`) · "
            f"**ReINTEL Classifier:** `{reintel_model or 'chưa bật'}`"
        )


def render_course_representation_tab(rep: TextRepresentationReport) -> None:
    """Tab 4: Phòng thí nghiệm Biểu diễn Văn bản (BoW, N-Grams, TF-IDF, Cosine VSM, t-SNE/PCA)."""
    pre = rep.preprocessing
    sw_sample = ", ".join(pre.sample_removed_stopwords) if pre.sample_removed_stopwords else "không có"

    pipeline_html = f"""
    <div style="padding:18px 22px;border-radius:18px;background:linear-gradient(135deg,#f5f3ff 0%,#ffffff 100%);border:1px solid #ddd6fe;margin-bottom:16px;">
      <div style="font-size:15px;font-weight:800;color:#4c1d95;margin-bottom:6px;">
        🎓 Đối chiếu Quy trình NLP 6 Bước &amp; Biểu diễn Văn bản trực tiếp trên Bài báo đang kiểm
      </div>
      <div style="font-size:13px;line-height:1.6;color:#334155;margin-bottom:10px;">
        Readifine kết hợp <strong>Classical NLP / Feature Engineering</strong> (BoW, N-Grams, TF-IDF, Luật miền tiếng Việt — <em>tính giải thích cao</em>) với <strong>Deep Learning Contextual Representations</strong> (mDeBERTa-v3, ELECTRA, bge-m3 — <em>nắm bắt ngữ cảnh, trật tự từ &amp; phủ định</em>).
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;">
        <span style="padding:4px 10px;border-radius:999px;background:#ffffff;border:1px solid #c4b5fd;color:#7c3aed;">1. Raw Text (Trafilatura)</span>
        <span style="padding:4px 10px;border-radius:999px;background:#ffffff;border:1px solid #c4b5fd;color:#7c3aed;">2. Cleaning &amp; Stopwords</span>
        <span style="padding:4px 10px;border-radius:999px;background:#ffffff;border:1px solid #c4b5fd;color:#7c3aed;">3. Tokenization (Word / Subword)</span>
        <span style="padding:4px 10px;border-radius:999px;background:#ffffff;border:1px solid #c4b5fd;color:#7c3aed;">4. VSM (TF-IDF + Dense Embedding)</span>
        <span style="padding:4px 10px;border-radius:999px;background:#ffffff;border:1px solid #c4b5fd;color:#7c3aed;">5. Hybrid Modeling (NLI + NER)</span>
        <span style="padding:4px 10px;border-radius:999px;background:#ffffff;border:1px solid #c4b5fd;color:#7c3aed;">6. Evaluation (Macro-F1)</span>
      </div>
    </div>

    <div class="rf-kpi-grid">
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">1. Tokenization &amp; Stopwords</div>
        <div class="rf-kpi-val">{pre.retained_content_token_count}/{pre.raw_token_count}</div>
        <div class="rf-kpi-note">Đã lọc {pre.stopword_removed_count} từ dừng cho BoW/TF-IDF ({html.escape(sw_sample[:34])})</div>
      </div>
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">2. Ma trận Bag-of-Words</div>
        <div class="rf-kpi-val">{pre.bow_matrix_shape[0]} × {pre.bow_matrix_shape[1]}</div>
        <div class="rf-kpi-note">Từ vựng |V| = {pre.bow_matrix_shape[1]} từ nội dung độc nhất</div>
      </div>
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">3. Độ thưa Vector (Sparsity)</div>
        <div class="rf-kpi-val" style="color:#d97706">{pre.bow_sparsity_pct:.1f}%</div>
        <div class="rf-kpi-note">Tỷ lệ phần tử bằng 0 trong BoW (so với 0% ở Dense Embedding)</div>
      </div>
      <div class="rf-kpi-card">
        <div class="rf-kpi-label">4. Bag of N-Grams (1..3)</div>
        <div class="rf-kpi-val" style="color:#7c3aed">{pre.ngram_vocab_size} chiều</div>
        <div class="rf-kpi-note">Unigram + Bigram + Trigram giữ trật tự cụm từ cục bộ</div>
      </div>
    </div>
    """
    st.markdown(_compact_html(pipeline_html), unsafe_allow_html=True)

    st.info(
        "💡 **Nguyên lý Stop Word Removal trong hệ thống (bám sát lý thuyết Tiền xử lý):** "
        "Ở nhánh **BoW / TF-IDF & truy xuất từ khóa**, hệ thống **loại bỏ từ dừng** (*của, và, các, tại...*) để giảm nhiễu chiều vector. "
        "Ngược lại, ở nhánh **Deep Learning (`mDeBERTa-v3` NLI & `ELECTRA` NER)**, hệ thống **giữ nguyên 100% từ dừng** vì trật tự từ và hư từ "
        "(*\"không có ai bị thương\"* khác hoàn toàn *\"có ai bị thương\"*) quyết định trực tiếp nhãn suy luận `Entailment / Contradiction`."
    )

    st.divider()
    # Phần B: TF-IDF & Bag of N-Grams
    st.subheader("📌 1. Trích xuất Đặc trưng & Từ khóa bằng BoW, N-Grams & TF-IDF")
    st.latex(
        r"\text{TF}(t, d) = \frac{\text{count}(t, d)}{|d|}, \qquad "
        r"\text{IDF}(t) = \ln\!\left(\frac{N}{\text{df}(t)}\right) + 1, \qquad "
        r"\text{TF-IDF}(t, d) = \text{TF}(t, d) \times \text{IDF}(t)"
    )

    col_tf_chart, col_tf_tbl = st.columns([1.2, 1], gap="large")
    with col_tf_chart:
        st.markdown("**Top 12 Đặc trưng Từ / Cụm N-Gram có Trọng số TF-IDF cao nhất**")
        if rep.top_terms:
            df_tf = pd.DataFrame(
                [
                    {
                        "Đặc trưng": r.term,
                        "Loại N-Gram": "Bigram (n=2)" if r.ngram_order >= 2 else "Unigram (n=1)",
                        "TF-IDF": r.tfidf_max,
                        "Tần suất BoW": r.bow_count,
                        "IDF": r.idf,
                    }
                    for r in rep.top_terms
                ]
            )
            tf_bar = (
                alt.Chart(df_tf)
                .mark_bar(cornerRadiusEnd=5, height=18)
                .encode(
                    y=alt.Y("Đặc trưng:N", sort="-x", title=None, axis=alt.Axis(labelLimit=180)),
                    x=alt.X("TF-IDF:Q", title="Trọng số TF-IDF chuẩn hóa L2"),
                    color=alt.Color(
                        "Loại N-Gram:N",
                        scale=alt.Scale(
                            domain=["Unigram (n=1)", "Bigram (n=2)"],
                            range=["#2563eb", "#059669"],
                        ),
                        legend=alt.Legend(orient="top", title=None),
                    ),
                    tooltip=["Đặc trưng", "Loại N-Gram", "TF-IDF", "Tần suất BoW", "IDF"],
                )
                .properties(height=alt.Step(28), padding={"top": 8, "bottom": 16, "left": 8, "right": 16})
                .configure_view(strokeWidth=0)
            )
            st.altair_chart(tf_bar, use_container_width=True)
        else:
            st.caption("Không đủ từ vựng để tính TF-IDF.")

    with col_tf_tbl:
        st.markdown("**Bảng định lượng Vector hóa (`CountVectorizer` & `TfidfVectorizer`)**")
        if rep.top_terms:
            tbl_df = pd.DataFrame(
                [
                    {
                        "Term / N-Gram": r.term,
                        "Bậc n": f"{r.ngram_order}-gram",
                        "BoW": r.bow_count,
                        "TF": f"{r.tf:.3f}",
                        "IDF": f"{r.idf:.2f}",
                        "TF-IDF": f"{r.tfidf_max:.3f}",
                    }
                    for r in rep.top_terms
                ]
            )
            st.dataframe(tbl_df, use_container_width=True, hide_index=True, height=365)

    st.divider()
    # Phần C: Vector Space Model Cosine Similarity vs Deep Learning NLI
    st.subheader("📐 2. Mô hình Không gian Vector (VSM) & Cosine Similarity vs. Deep Learning NLI")
    st.latex(
        r"\text{similarity} = \cos(\theta) = \frac{\mathbf{A} \cdot \mathbf{B}}{\|\mathbf{A}\|_2 \, \|\mathbf{B}\|_2} "
        r"= \frac{\sum_{i=1}^{|V|} A_i B_i}{\sqrt{\sum_{i=1}^{|V|} A_i^2} \, \sqrt{\sum_{i=1}^{|V|} B_i^2}}"
    )
    st.caption(
        "So sánh trực tiếp trên từng đoạn văn của bài báo với Tiêu đề: **TF-IDF Cosine** & **Bag-of-N-Grams Cosine** "
        "chỉ đo độ trùng lặp từ vựng bề mặt (dễ bị đánh lừa khi đảo trật tự từ kiểu *'dog bites man'* vs *'man bites dog'* hoặc câu phủ định), "
        "trong khi **Deep Learning Contextual Representation (`mDeBERTa-v3`)** đo xác suất suy luận ngữ nghĩa thực sự."
    )

    if rep.vsm_vs_dl:
        cmp_rows = []
        ordered_p = [r.label for r in rep.vsm_vs_dl]
        for r in rep.vsm_vs_dl:
            for method_lbl, score_val in [
                ("1. VSM: TF-IDF Cosine", r.tfidf_cosine),
                ("2. VSM: Bag-of-N-Grams (1..3) Cosine", r.ngram_cosine),
                ("3. Deep Learning: mDeBERTa-v3 NLI Entailment", r.dl_nli_entailment),
            ]:
                cmp_rows.append(
                    {
                        "Đoạn": r.label,
                        "Phương pháp biểu diễn": method_lbl,
                        "Điểm tương đồng / Suy luận": score_val,
                        "Trích đoạn": r.preview,
                    }
                )
        df_cmp = pd.DataFrame(cmp_rows)
        cmp_chart = (
            alt.Chart(df_cmp)
            .mark_bar(cornerRadiusEnd=4)
            .encode(
                x=alt.X("Đoạn:N", sort=ordered_p, title=None, axis=alt.Axis(labelAngle=0)),
                xOffset="Phương pháp biểu diễn:N",
                y=alt.Y(
                    "Điểm tương đồng / Suy luận:Q",
                    scale=alt.Scale(domain=[0, 1]),
                    title="Điểm số [0.0 – 1.0]",
                ),
                color=alt.Color(
                    "Phương pháp biểu diễn:N",
                    scale=alt.Scale(
                        domain=[
                            "1. VSM: TF-IDF Cosine",
                            "2. VSM: Bag-of-N-Grams (1..3) Cosine",
                            "3. Deep Learning: mDeBERTa-v3 NLI Entailment",
                        ],
                        range=["#60a5fa", "#818cf8", "#10b981"],
                    ),
                    legend=alt.Legend(orient="top", title=None, labelLimit=280),
                ),
                tooltip=["Đoạn", "Phương pháp biểu diễn", alt.Tooltip("Điểm tương đồng / Suy luận:Q", format=".3f"), "Trích đoạn"],
            )
            .properties(height=270, padding={"top": 10, "bottom": 16, "left": 8, "right": 16})
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(cmp_chart, use_container_width=True)

    st.divider()
    # Phần D: Giảm chiều trực quan hóa không gian vector 2D (t-SNE / PCA)
    st.subheader(f"🌌 3. Trực quan hóa Không gian Vector 2 Chiều ({rep.projection_method})")
    st.caption(
        "Chiếu các vector biểu diễn của **Tiêu đề**, **Các đoạn văn trong bài**, **Nhận định (Claims)** và **Bằng chứng nguồn ngoài** "
        "xuống mặt phẳng 2D (tương tự cơ chế *Embedding Projector / t-SNE* trong bài giảng) để quan sát sự phân cụm ngữ nghĩa."
    )
    if len(rep.points_2d) >= 2:
        df_2d = pd.DataFrame([p.model_dump() for p in rep.points_2d])
        cat_scale = alt.Scale(
            domain=[
                "Tiêu đề bài báo",
                "Đoạn văn thân bài",
                "Nhận định (Claim)",
                "Bằng chứng nguồn ngoài",
            ],
            range=["#dc2626", "#2563eb", "#7c3aed", "#059669"],
        )
        pts = (
            alt.Chart(df_2d)
            .mark_circle(size=150, opacity=0.88, stroke="#ffffff", strokeWidth=2)
            .encode(
                x=alt.X("x:Q", scale=alt.Scale(padding=28), title="Chiều giảm chiều thứ 1 (Dim 1)"),
                y=alt.Y("y:Q", scale=alt.Scale(padding=28), title="Chiều giảm chiều thứ 2 (Dim 2)"),
                color=alt.Color(
                    "category:N",
                    scale=cat_scale,
                    legend=alt.Legend(orient="top", title=None, labelLimit=220),
                ),
                tooltip=[
                    alt.Tooltip("label:N", title="Đơn vị"),
                    alt.Tooltip("category:N", title="Nhóm"),
                    alt.Tooltip("cosine_to_title:Q", title="Cosine với Tiêu đề", format=".3f"),
                    alt.Tooltip("preview:N", title="Nội dung"),
                ],
            )
        )
        txt_labels = (
            alt.Chart(df_2d)
            .mark_text(dy=-13, fontSize=11, fontWeight="bold")
            .encode(
                x="x:Q",
                y="y:Q",
                text="label:N",
                color=alt.Color("category:N", scale=cat_scale, legend=None),
            )
        )
        scatter = (
            (pts + txt_labels)
            .properties(height=330, padding={"top": 12, "bottom": 16, "left": 12, "right": 16})
            .interactive()
            .configure_view(strokeWidth=0)
        )
        st.altair_chart(scatter, use_container_width=True)

    st.divider()
    # Phần E: Bảng ánh xạ toàn bộ học phần NLP -> Readifine (bảng HTML tự xuống dòng, không cuộn ngang)
    st.subheader("🗺️ 4. Bảng Ánh xạ Nội dung Học phần NLP ↔ Kiến trúc Thực tế của Readifine")
    syllabus_rows = [
        (
            "1. Quy trình NLP 6 bước & Feature Engineering",
            "Classical Handcrafted Features vs. Deep Learning Pipeline",
            "Kiến trúc Hybrid: kết hợp đặc trưng thống kê & luật giải thích được (Luồng 1) với mạng sâu Transformer & Grounding (Luồng 1 + 2), đánh giá định lượng bằng Accuracy & Macro-F1 trên ViFactCheck.",
        ),
        (
            "2. Tiền xử lý văn bản (Text Pre-processing)",
            "Tokenization (Word / Morpheme / Subword) & Stop Word Removal",
            "Loại bỏ từ dừng tiếng Việt khi tính BoW / TF-IDF để giảm chiều nhiễu; giữ nguyên 100% từ dừng & tách subword SentencePiece/WordPiece khi chạy mDeBERTa-v3 NLI và ELECTRA NER để bảo toàn sắc thái phủ định.",
        ),
        (
            "3. Rule-based vs. Machine Learning-based Systems",
            "Kết hợp mẫu quy tắc (regex / lexicon) với mô hình học từ dữ liệu",
            "Rule-based bắt từ khóa giật tít, cụm dẫn nguồn & số liệu (heuristics.py); ML-based dùng NLI, NER và bộ phân loại ViSoBERT fine-tune trên ReINTEL (reintel.py).",
        ),
        (
            "4. 10 Kỹ thuật Trích xuất Dữ liệu NLP",
            "TF-IDF, Keyword Extraction, Embeddings, Summarization, NER, Tone",
            "Áp dụng 8/10 kỹ thuật: (1) Tokenization, (3) Stopwords, (4) TF-IDF, (5) Keyword/Claim Extraction, (6) Dense Embeddings (bge-m3), (7) Sensational Tone, (9) Summarization (ViT5), (10) NER (ELECTRA).",
        ),
        (
            "5 & 6. Vector Space Model, Cosine, BoW, N-Grams, TF-IDF",
            "CountVectorizer, ngram_range=(1, 3), TfidfVectorizer, cos(θ)",
            "Tính trực tiếp trên bài báo ở Tab 4 (text_representation.py) và dùng tích vô hướng vector chuẩn hóa L2 (cos θ) trong hf_verifier.py để truy xuất nhanh đoạn bằng chứng liên quan.",
        ),
        (
            "7 & 8. Distributed & Universal Text Representations",
            "Dense Embeddings (d=50..1024), Contextual Transformers (BERT/DeBERTa)",
            "BAAI/bge-m3 (vector dày 1024 chiều, khắc phục OOV & độ thưa >65% của BoW) kết hợp Cross-Encoder bge-reranker-v2-m3 và mDeBERTa-v3 fine-tune trên ViFactCheck + ViNLI.",
        ),
        (
            "9. Trực quan hóa Embeddings (Visualizing Embeddings)",
            "Giảm chiều không gian nhiều chiều xuống 2D bằng t-SNE / PCA",
            "Biểu đồ phân cụm không gian vector 2D tương tác ngay phía trên (sklearn.manifold.TSNE / PCA), quan sát trực tiếp cụm ngữ nghĩa giữa Tiêu đề, Đoạn văn, Claim và Bằng chứng nguồn ngoài.",
        ),
    ]
    tr_html = "".join(
        f"<tr style='border-bottom:1px solid #e2e8f0;'>"
        f"<td style='padding:11px 14px;font-weight:800;color:#4c1d95;width:25%;vertical-align:top;'>{html.escape(c1)}</td>"
        f"<td style='padding:11px 14px;font-weight:600;color:#0f172a;width:27%;vertical-align:top;'>{html.escape(c2)}</td>"
        f"<td style='padding:11px 14px;color:#334155;line-height:1.55;vertical-align:top;'>{html.escape(c3)}</td>"
        f"</tr>"
        for c1, c2, c3 in syllabus_rows
    )
    table_html = f"""
    <div style="border:1px solid #ede9fe;border-radius:16px;overflow:hidden;background:#ffffff;">
      <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
        <thead>
          <tr style="background:#f5f3ff;border-bottom:1px solid #ddd6fe;color:#4c1d95;font-size:12px;text-transform:uppercase;letter-spacing:0.03em;">
            <th style="padding:11px 14px;">Chuyên đề Giáo trình NLP</th>
            <th style="padding:11px 14px;">Lý thuyết / Thuật toán</th>
            <th style="padding:11px 14px;">Hiện thực hóa cụ thể trong Readifine</th>
          </tr>
        </thead>
        <tbody>{tr_html}</tbody>
      </table>
    </div>
    """
    st.markdown(_compact_html(table_html), unsafe_allow_html=True)
