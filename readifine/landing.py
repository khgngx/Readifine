# ruff: noqa: E501
"""Landing page Readifine theo tông màu Tím Indigo–Orchid của App Icon & Mascot đọc báo.

Thiết kế tham chiếu bản phác thảo của người dùng:
- App Icon thật (`readifine/assets/app_icon.png`) dạng base64 nhúng trực tiếp.
- Mascot thỏ trắng quàng khăn tím chấm tròn đọc báo (SVG vector nền trong suốt, sắc nét mọi màn hình).
- Chuyển động (animation) tinh tế, vừa phải (`±4..6px`, dòng tín hiệu chạy dọc nhánh đối chiếu, hỗ trợ `prefers-reduced-motion`).
- Ô dán URL bài báo hoạt động thật ngay trên Landing Page (`?mode=app&url=...`) + nút CTA `Bắt đầu vào dự án →`.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from pathlib import Path

from readifine.ui_theme import SCALE_CSS

FONT_LINK_HTML = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=JetBrains+Mono:wght@500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap">'
)


@lru_cache(maxsize=1)
def get_app_icon_data_uri() -> str:
    """Đọc `readifine/assets/app_icon.png` thành chuỗi data URI base64."""
    icon_path = Path(__file__).resolve().parent / "assets" / "app_icon.png"
    if not icon_path.exists():
        return ""
    b64 = base64.b64encode(icon_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


LANDING_CSS = (
    SCALE_CSS
    + """
:root {
  --rf-ink: #0f172a;
  --rf-ink-soft: #1e1b4b;
  --rf-muted: #4c556e;
  --rf-muted-light: #7c859e;
  --rf-violet: #7c3aed;
  --rf-violet-deep: #5b21b6;
  --rf-orchid: #c084fc;
  --rf-indigo: #4f46e5;
  --rf-glass-bg: linear-gradient(135deg, rgba(255,255,255,0.84) 0%, rgba(255,255,255,0.58) 55%, rgba(243,232,255,0.72) 100%);
  --rf-glass-border: rgba(255, 255, 255, 0.9);
  --rf-glass-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.98),
    inset 0 -1px 2px rgba(167, 139, 250, 0.24),
    0 18px 42px -14px rgba(109, 40, 217, 0.16),
    0 4px 12px -2px rgba(15, 23, 42, 0.05);
}

@keyframes rfFadeUp {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes rfFloatSlow {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-13px) rotate(-1.2deg); }
}

@keyframes rfFloatAlt {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(11px) rotate(1.2deg); }
}

@keyframes rfMascotBob {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-4px) rotate(0.4deg); }
}

@keyframes rfPulseDash {
  to { stroke-dashoffset: -48; }
}

@keyframes rfSoftGlow {
  0%, 100% { opacity: 0.45; transform: scale(1); }
  50% { opacity: 0.72; transform: scale(1.04); }
}

.rf-shell, .rf-shell * {
  box-sizing: border-box;
  font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
}

.rf-shell {
  position: relative;
  width: 100%;
  min-height: 100vh;
  color: var(--rf-ink);
  background: #ffffff;
  overflow-x: hidden;
  padding-bottom: 68px;
}

/* Hero top backdrop matching mockup: airy lavender-white on left -> rich amethyst-indigo glow on top-right */
.rf-hero-backdrop {
  position: relative;
  width: 100%;
  background:
    radial-gradient(ellipse 58% 520px at 84% 26%, rgba(124, 58, 237, 0.34) 0%, rgba(167, 139, 250, 0.22) 45%, rgba(255, 255, 255, 0) 78%),
    radial-gradient(ellipse 50% 420px at 14% 10%, rgba(196, 181, 253, 0.26) 0%, rgba(255, 255, 255, 0) 72%),
    linear-gradient(180deg, #f3efff 0%, #f8f6ff 56%, #ffffff 100%);
  padding: 20px 24px 36px;
  border-bottom: 1px solid rgba(233, 213, 255, 0.45);
  overflow: hidden;
}

.rf-constellation {
  position: absolute;
  top: 0;
  right: 0;
  width: 560px;
  height: 460px;
  pointer-events: none;
  opacity: 0.65;
}

.rf-container {
  position: relative;
  z-index: 2;
  max-width: var(--rf-content);
  margin: 0 auto;
}

.rf-liquid-glass {
  background: var(--rf-glass-bg);
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border: 1px solid var(--rf-glass-border);
  box-shadow: var(--rf-glass-shadow);
}

/* Navbar */
.rf-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 14px 10px 18px;
  border-radius: var(--rf-r-lg);
  background: rgba(255, 255, 255, 0.86);
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  border: 1px solid rgba(233, 213, 255, 0.85);
  box-shadow: 0 10px 30px -16px rgba(91, 33, 182, 0.16);
  margin-bottom: 36px;
  animation: rfFadeUp 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.rf-brand {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  font-weight: 800;
  font-size: 18px;
  letter-spacing: -0.025em;
  color: var(--rf-ink-soft) !important;
  text-decoration: none !important;
}

.rf-brand-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  object-fit: cover;
  box-shadow: 0 6px 14px -4px rgba(109, 40, 217, 0.42);
  border: 1.5px solid rgba(255, 255, 255, 0.9);
  transition: transform 0.25s ease;
}

.rf-brand:hover .rf-brand-icon {
  transform: rotate(-5deg) scale(1.05);
}

.rf-nav-links {
  display: flex;
  align-items: center;
  gap: 28px;
}

.rf-nav-links a {
  font-size: var(--rf-fs-ui);
  font-weight: 600;
  color: #334155 !important;
  text-decoration: none !important;
  transition: color 0.18s ease;
}

.rf-nav-links a:hover {
  color: var(--rf-violet) !important;
}

/* Primary Purple Gradient Pill Button */
.rf-btn-purple {
  min-height: var(--rf-ctl);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 0 18px;
  border-radius: var(--rf-r-sm);
  background: linear-gradient(135deg, #8b5cf6 0%, #6d28d9 100%);
  color: #ffffff !important;
  font-size: var(--rf-fs-ui);
  font-weight: 700;
  letter-spacing: -0.01em;
  text-decoration: none !important;
  border: 1px solid rgba(255, 255, 255, 0.24);
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.38),
    0 10px 22px -6px rgba(109, 40, 217, 0.48);
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease, filter 0.22s ease;
  cursor: pointer;
  white-space: nowrap;
}

.rf-btn-purple:hover {
  transform: translateY(-2px);
  filter: brightness(1.05);
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.48),
    0 14px 28px -6px rgba(109, 40, 217, 0.6);
  color: #ffffff !important;
}

/* 2-Column Hero Grid */
.rf-hero-grid {
  display: grid;
  grid-template-columns: 1.08fr 0.92fr;
  align-items: center;
  gap: 32px;
  padding: 8px 0 28px;
}

.rf-hero-left {
  text-align: left;
  animation: rfFadeUp 0.65s 0.08s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.rf-badge-pill {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 6px 14px 6px 8px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.86);
  border: 1px solid rgba(216, 180, 254, 0.85);
  box-shadow: 0 6px 18px -8px rgba(124, 58, 237, 0.22);
  font-size: var(--rf-fs-small);
  font-weight: 700;
  color: var(--rf-violet-deep);
  margin-bottom: 18px;
}

.rf-badge-mini-icon {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid #e9d5ff;
}

.rf-hero-h1 {
  font-size: clamp(32px, 3.9vw, var(--rf-fs-display)) !important;
  line-height: 1.16 !important;
  font-weight: 800 !important;
  letter-spacing: -0.032em !important;
  color: var(--rf-ink) !important;
  margin: 0 0 16px !important;
  padding: 0 !important;
  text-align: left !important;
}

.rf-gradient-text {
  background: linear-gradient(135deg, #6d28d9 0%, #9333ea 55%, #4f46e5 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.rf-hero-lead {
  font-size: var(--rf-fs-lead) !important;
  line-height: 1.62 !important;
  font-weight: 500 !important;
  color: var(--rf-muted) !important;
  margin: 0 0 24px !important;
  max-width: 480px !important;
  text-align: left !important;
}

/* Interactive Search / URL Card inside Hero */
.rf-search-card {
  padding: 14px 16px;
  border-radius: 20px;
  max-width: 510px;
  transition: box-shadow 0.25s ease, transform 0.25s ease;
}

.rf-search-card:focus-within {
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 1),
    0 20px 44px -12px rgba(124, 58, 237, 0.28),
    0 0 0 2px rgba(139, 92, 246, 0.35);
}

.rf-search-row {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 11px;
}

.rf-url-input {
  height: var(--rf-ctl-lg);
  box-sizing: border-box;
  flex: 1;
  min-width: 0;
  padding: 0 14px;
  border-radius: var(--rf-r-sm);
  border: 1px solid rgba(203, 213, 225, 0.85);
  background: rgba(255, 255, 255, 0.95);
  font-size: var(--rf-fs-body);
  font-weight: 500;
  color: var(--rf-ink);
  outline: none;
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}

.rf-url-input:focus {
  border-color: #8b5cf6;
  box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.15);
}

.rf-url-input::placeholder {
  color: #94a3b8;
}

.rf-search-toggles {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 0 4px;
  font-size: var(--rf-fs-small);
  font-weight: 700;
  color: #475569;
}

.rf-toggle-group {
  display: inline-flex;
  align-items: center;
  gap: 16px;
}

.rf-toggle-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.rf-check-dot {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: var(--rf-violet);
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  font-weight: 800;
}

.rf-switch-pill {
  width: 28px;
  height: 16px;
  border-radius: 999px;
  background: linear-gradient(90deg, #8b5cf6, #6d28d9);
  position: relative;
  display: inline-block;
}

.rf-switch-pill::after {
  content: '';
  position: absolute;
  right: 2px;
  top: 2px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ffffff;
}

.rf-quick-enter {
  font-size: var(--rf-fs-small);
  font-weight: 700;
  color: var(--rf-violet) !important;
  text-decoration: none !important;
}

.rf-quick-enter:hover {
  text-decoration: underline !important;
}

/* Right Hero Mascot Stage */
.rf-hero-right {
  position: relative;
  height: 356px;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: rfFadeUp 0.7s 0.16s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.rf-mascot-glow {
  position: absolute;
  width: 290px;
  height: 290px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(168, 85, 247, 0.34) 0%, rgba(129, 140, 248, 0.14) 55%, rgba(255, 255, 255, 0) 75%);
  animation: rfSoftGlow 5.5s ease-in-out infinite;
  pointer-events: none;
}

.rf-mascot-svg {
  position: relative;
  z-index: 2;
  width: 278px;
  height: 292px;
  filter: drop-shadow(0 20px 30px rgba(91, 33, 182, 0.18));
  animation: rfMascotBob 5.6s ease-in-out infinite;
}

/* Floating Glass Badges around Mascot */
.rf-m-card {
  position: absolute;
  z-index: 3;
  padding: 11px 15px;
  border-radius: 16px;
  text-align: left;
  transition: transform 0.25s ease;
}

.rf-m-card-f1 {
  top: 22px;
  left: 14px;
  animation: rfFloatSlow 4.2s ease-in-out infinite;
}

.rf-m-card-lat {
  top: 150px;
  left: 0px;
  animation: rfFloatAlt 4.8s 0.6s ease-in-out infinite;
}

.rf-m-card-chk {
  top: 42px;
  right: 12px;
  padding: 10px 14px;
  display: flex;
  align-items: center;
  gap: 9px;
  animation: rfFloatAlt 3.9s 0.3s ease-in-out infinite;
}

.rf-m-card-mod {
  bottom: 44px;
  right: 4px;
  animation: rfFloatSlow 4.5s 0.9s ease-in-out infinite;
}

.rf-m-num {
  font-size: var(--rf-fs-h2);
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--rf-violet-deep);
  line-height: 1.1;
}

.rf-m-lbl {
  font-size: var(--rf-fs-micro);
  font-weight: 600;
  color: var(--rf-muted);
  line-height: 1.3;
}

/* Ecosystem Trust Pills */
.rf-trust-wrap {
  text-align: center;
  padding: 14px 0 6px;
  animation: rfFadeUp 0.65s 0.22s cubic-bezier(0.22, 1, 0.36, 1) both;
}

.rf-trust-title {
  font-size: var(--rf-fs-small);
  font-weight: 600;
  color: var(--rf-muted-light);
  margin-bottom: 14px;
}

.rf-trust-pills {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 12px;
}

.rf-eco-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 14px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(226, 232, 240, 0.95);
  box-shadow: 0 4px 12px -4px rgba(15, 23, 42, 0.06);
  font-size: var(--rf-fs-small);
  font-weight: 700;
  color: #334155;
  transition: transform 0.2s ease, border-color 0.2s ease;
}

.rf-eco-pill:hover {
  transform: translateY(-2px);
  border-color: #c4b5fd;
}

/* Main Content Body */
.rf-body-section {
  max-width: calc(var(--rf-content) + 48px);
  margin: 0 auto;
  padding: 48px 24px 0;
}

.rf-sec-heading {
  text-align: center !important;
  font-size: clamp(23px, 2.6vw, var(--rf-fs-h1)) !important;
  line-height: 1.24 !important;
  font-weight: 800 !important;
  letter-spacing: -0.028em !important;
  color: var(--rf-ink) !important;
  margin: 0 auto 12px !important;
  max-width: 650px !important;
}

.rf-sec-desc {
  text-align: center !important;
  font-size: var(--rf-fs-title) !important;
  line-height: 1.62 !important;
  color: var(--rf-muted) !important;
  max-width: 600px !important;
  margin: 0 auto 38px !important;
}

/* 2 Wide Flow Cards matching mockup */
.rf-flows-grid {
  display: grid;
  grid-template-columns: 1fr 1.08fr;
  gap: 24px;
  margin-bottom: 26px;
}

.rf-flow-card {
  padding: 24px 26px;
  border-radius: var(--rf-r-lg);
  background: #ffffff;
  border: 1px solid #ede9fe;
  box-shadow:
    0 18px 42px -18px rgba(91, 33, 182, 0.12),
    0 2px 8px rgba(15, 23, 42, 0.03);
  transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.26s ease;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.rf-flow-card:hover {
  transform: translateY(-4px);
  box-shadow:
    0 24px 48px -16px rgba(124, 58, 237, 0.2),
    0 4px 12px rgba(15, 23, 42, 0.04);
}

.rf-flow-card-title {
  font-size: var(--rf-fs-h3) !important;
  font-weight: 800 !important;
  letter-spacing: -0.02em !important;
  color: var(--rf-ink) !important;
  margin: 0 0 18px !important;
}

.rf-flow-card-title span {
  color: var(--rf-violet);
}

.rf-f1-inner {
  display: grid;
  grid-template-columns: 1.18fr 0.82fr;
  gap: 14px;
  align-items: stretch;
  margin-bottom: 18px;
}

.rf-f1-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
}

.rf-f1-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 13px;
  border-radius: 12px;
  background: #faf8ff;
  border: 1px solid #ede9fe;
  font-size: var(--rf-fs-small);
  font-weight: 700;
  color: #1e293b;
  transition: background 0.2s ease, transform 0.2s ease;
}

.rf-f1-item:hover {
  background: #f3e8ff;
  transform: translateX(3px);
}

.rf-f1-item-left {
  display: inline-flex;
  align-items: center;
  gap: 9px;
}

.rf-f1-icon {
  width: 24px;
  height: 24px;
  border-radius: 7px;
  background: #ede9fe;
  color: var(--rf-violet);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 800;
}

.rf-f1-chart-card {
  padding: 14px;
  border-radius: 16px;
  background: linear-gradient(180deg, #faf7ff 0%, #ffffff 100%);
  border: 1px solid #e9d5ff;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.rf-f1-score {
  font-size: var(--rf-fs-h2);
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--rf-violet-deep);
  line-height: 1.05;
}

.rf-f1-score-lbl {
  font-size: var(--rf-fs-micro);
  font-weight: 600;
  color: var(--rf-muted);
}

/* Powered by footer */
.rf-powered {
  padding-top: 14px;
  border-top: 1px solid #f1f5f9;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.rf-powered-lbl {
  font-size: var(--rf-fs-micro);
  font-weight: 600;
  color: var(--rf-muted-light);
  margin-right: 4px;
}

.rf-pow-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px;
  border-radius: 999px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  font-size: var(--rf-fs-micro);
  font-weight: 700;
  color: #334155;
}

/* Animated pulse line in Flow 2 diagram */
.rf-branch-pulse {
  stroke-dasharray: 6 10;
  animation: rfPulseDash 2.6s linear infinite;
}

/* 5-Model Horizontal Pipeline Card */
.rf-pipe-card {
  padding: 24px 26px;
  border-radius: var(--rf-r-lg);
  background: linear-gradient(180deg, #faf8ff 0%, #f5f3ff 100%);
  border: 1px solid #e9d5ff;
  box-shadow: 0 14px 34px -18px rgba(109, 40, 217, 0.14);
  margin-bottom: 32px;
}

.rf-pipe-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 18px;
}

.rf-pipe-heading {
  font-size: var(--rf-fs-h3);
  font-weight: 800;
  color: var(--rf-ink);
}

.rf-pipe-tags {
  display: flex;
  gap: 8px;
}

.rf-pipe-tag {
  padding: 4px 11px;
  border-radius: 999px;
  background: #ffffff;
  border: 1px solid #ddd6fe;
  font-size: var(--rf-fs-micro);
  font-weight: 700;
  color: var(--rf-violet-deep);
}

.rf-pipe-row {
  display: grid;
  grid-template-columns: 1fr auto 1fr auto 1fr auto 1fr auto 1fr;
  align-items: center;
  gap: 8px;
}

.rf-pipe-node {
  padding: 14px 14px;
  border-radius: 16px;
  background: #ffffff;
  border: 1px solid #ede9fe;
  box-shadow: 0 6px 16px -10px rgba(91, 33, 182, 0.14);
  transition: transform 0.22s ease, border-color 0.22s ease;
}

.rf-pipe-node:hover {
  transform: translateY(-3px);
  border-color: #a78bfa;
}

.rf-pipe-node-ic {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  background: #f3e8ff;
  color: var(--rf-violet);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 13px;
  font-weight: 800;
  margin-bottom: 9px;
}

.rf-pipe-node-title {
  font-size: var(--rf-fs-ui);
  font-weight: 800;
  color: var(--rf-ink);
  margin-bottom: 2px;
}

.rf-pipe-node-sub {
  font-family: 'JetBrains Mono', monospace;
  font-size: var(--rf-fs-micro);
  color: var(--rf-muted-light);
}

.rf-pipe-arrow {
  color: #a78bfa;
  font-size: 16px;
  font-weight: 800;
  user-select: none;
}

/* Bottom CTA Card with Mascot on Left */
.rf-cta-banner {
  position: relative;
  display: grid;
  grid-template-columns: 170px 1fr;
  align-items: center;
  gap: 24px;
  padding: 24px 32px 24px 26px;
  border-radius: var(--rf-r-lg);
  background:
    radial-gradient(circle at 88% 20%, rgba(167, 139, 250, 0.28) 0%, rgba(255, 255, 255, 0) 60%),
    linear-gradient(135deg, #f3e8ff 0%, #faf5ff 52%, #eef2ff 100%);
  border: 1px solid #d8b4fe;
  box-shadow:
    inset 0 1px 2px rgba(255, 255, 255, 0.95),
    0 20px 46px -20px rgba(109, 40, 217, 0.22);
  overflow: hidden;
}

.rf-cta-mascot-wrap {
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.rf-cta-content {
  text-align: left;
}

.rf-cta-content h3 {
  font-size: var(--rf-fs-h2) !important;
  font-weight: 800 !important;
  letter-spacing: -0.025em !important;
  color: var(--rf-ink) !important;
  margin: 0 0 8px !important;
}

.rf-cta-content p {
  font-size: var(--rf-fs-body) !important;
  line-height: 1.58 !important;
  color: var(--rf-muted) !important;
  margin: 0 0 16px !important;
  max-width: 580px !important;
}

.rf-cta-form {
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 580px;
  flex-wrap: wrap;
}

/* Ô nhập và nút đi kèm cao bằng nhau */
.rf-search-row .rf-btn-purple, .rf-cta-form .rf-btn-purple {
  min-height: var(--rf-ctl-lg);
}
/* Streamlit tự thêm lề và biểu tượng liên kết vào tiêu đề, làm lệch tâm và giãn khoảng cách */
.rf-shell :is(h1, h2, h3) {
  padding: 0 !important;
}
.rf-shell [data-testid="stHeaderActionElements"] {
  display: none !important;
}

@media (max-width: 960px) {
  .rf-hero-grid, .rf-flows-grid {
    grid-template-columns: minmax(0, 1fr);
  }
  .rf-nav-links {
    display: none;
  }
  .rf-pipe-row {
    grid-template-columns: 1fr 1fr;
  }
  .rf-pipe-arrow {
    display: none;
  }
  .rf-cta-banner {
    grid-template-columns: 1fr;
    text-align: center;
  }
  .rf-cta-content {
    text-align: center;
  }
}

@media (max-width: 560px) {
  .rf-search-row, .rf-cta-form {
    flex-wrap: wrap;
  }
  .rf-search-row > *, .rf-cta-form > :not([type="hidden"]) {
    flex: 1 1 100% !important;
    justify-content: center;
  }
}

/* ===== Interactive motion (idle vs hover) ===== */
.rf-orbit { position: absolute; inset: 0; pointer-events: none; z-index: 3;
  transition: rotate 3.4s cubic-bezier(0.45, 0, 0.2, 1), scale 1.2s ease; }
.rf-orbit .rf-m-card { pointer-events: auto; cursor: pointer;
  transition: rotate 3.4s cubic-bezier(0.45, 0, 0.2, 1), scale 0.3s ease, box-shadow 0.3s ease; }
.rf-hero-right:hover .rf-orbit { rotate: 360deg; scale: 0.88; }
.rf-hero-right:hover .rf-orbit .rf-m-card { rotate: -360deg; scale: 1.14; }
.rf-orbit .rf-m-card:hover { scale: 1.3 !important; box-shadow: 0 18px 36px -10px rgba(124,58,237,0.55); z-index: 6; }
.rf-mascot-svg { transition: scale 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), rotate 0.5s ease, filter 0.4s ease; cursor: pointer; transform-origin: 50% 90%; }
.rf-hero-right:hover .rf-mascot-svg { scale: 1.06; rotate: -2.5deg; animation-duration: 2.2s; filter: drop-shadow(0 26px 38px rgba(124,58,237,0.38)); }
.rf-hero-right:hover .rf-mascot-glow { animation-duration: 1.6s; scale: 1.25; }
.rf-mascot-glow { transition: scale 0.6s ease; }
.rf-mascot-svg:active { scale: 0.95 1.07; rotate: 2deg; }
.rf-constellation { transition: opacity 0.5s ease; }
.rf-hero-right:hover ~ * .rf-constellation, .rf-hero-grid:hover .rf-constellation { animation: rfConstSpin 40s linear infinite; transform-origin: 50% 50%; }
@keyframes rfConstSpin { to { transform: rotate(360deg); } }

.rf-btn-purple { position: relative; overflow: hidden; transition: transform 0.2s ease, box-shadow 0.25s ease; }
.rf-btn-purple::after { content: ""; position: absolute; top: 0; left: -80%; width: 50%; height: 100%;
  background: linear-gradient(100deg, transparent, rgba(255,255,255,0.45), transparent); transform: skewX(-20deg); transition: left 0.6s ease; }
.rf-btn-purple:hover { transform: translateY(-2px) scale(1.04); box-shadow: 0 12px 26px -8px rgba(124,58,237,0.65); }
.rf-btn-purple:hover::after { left: 130%; }
.rf-btn-purple:active { transform: translateY(1px) scale(0.96); box-shadow: 0 3px 8px -3px rgba(124,58,237,0.6); }
.rf-eco-pill, .rf-pow-chip, .rf-pipe-tag { transition: transform 0.25s cubic-bezier(0.34,1.56,0.64,1), box-shadow 0.25s ease; }
.rf-eco-pill:hover, .rf-pow-chip:hover, .rf-pipe-tag:hover { transform: translateY(-3px) rotate(-2deg) scale(1.06); box-shadow: 0 8px 18px -8px rgba(124,58,237,0.5); }
.rf-nav-links a { transition: transform 0.2s ease, color 0.2s ease; display: inline-block; }
.rf-nav-links a:hover { transform: translateY(-2px); color: #7c3aed; }
.rf-brand-icon { transition: rotate 0.5s cubic-bezier(0.34,1.56,0.64,1); }
.rf-brand:hover .rf-brand-icon { rotate: 360deg; }
.rf-url-input { transition: box-shadow 0.25s ease, transform 0.25s ease; }
.rf-url-input:focus { box-shadow: 0 0 0 4px rgba(124,58,237,0.18); transform: scale(1.015); outline: none; }

/* Flow 1 */
.rf-f1-item { transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease; }
.rf-f1-item:hover { transform: translateX(8px); border-color: #a78bfa; box-shadow: 0 10px 22px -12px rgba(124,58,237,0.5); }
.rf-f1-icon { display: inline-flex; transition: rotate 0.4s cubic-bezier(0.34,1.56,0.64,1), scale 0.3s ease; }
.rf-f1-item:hover .rf-f1-icon { rotate: 360deg; scale: 1.2; }
.rf-f1-chart-card { transition: transform 0.3s ease, box-shadow 0.3s ease; }
.rf-f1-chart-card:hover { transform: translateY(-4px) scale(1.03); box-shadow: 0 16px 30px -14px rgba(124,58,237,0.5); }
.rf-f1-chart-card svg path { stroke-dasharray: 400; stroke-dashoffset: 0; }
.rf-f1-chart-card:hover svg path { animation: rfDraw 1.2s ease both; }
@keyframes rfDraw { from { stroke-dashoffset: 400; } to { stroke-dashoffset: 0; } }

/* Flow 2 */
.rf-hub { transform-box: fill-box; transform-origin: center; animation: rfHub 2.6s ease-in-out infinite; }
.rf-hub-ring { transform-box: fill-box; transform-origin: center; animation: rfRing 2.6s ease-out infinite; }
@keyframes rfHub { 0%,100% { scale: 1; } 50% { scale: 1.07; } }
@keyframes rfRing { 0% { scale: 1; opacity: 0.8; } 100% { scale: 1.9; opacity: 0; } }
.rf-flow-card:hover .rf-branch-pulse { animation-duration: 0.55s; stroke-width: 2.8; }
.rf-flow-card:hover .rf-hub { animation-duration: 0.8s; }
.rf-flow-card:hover .rf-hub-ring { animation-duration: 0.9s; }
.rf-sig { filter: drop-shadow(0 0 3px rgba(124,58,237,0.9)); transition: r 0.3s ease; }
.rf-flow-card:hover .rf-sig { r: 5px; }
.rf-src { transition: translate 0.3s cubic-bezier(0.34,1.56,0.64,1); cursor: pointer; }
.rf-src:hover { translate: -10px 0; }
.rf-src:hover rect { stroke: #7c3aed; fill: #f5f3ff; }

/* Pipeline */
@keyframes rfArrow { 0%,100% { transform: translateX(0); opacity: 0.6; } 50% { transform: translateX(5px); opacity: 1; } }
.rf-pipe-arrow { display: inline-block; animation: rfArrow 1.6s ease-in-out infinite; }
.rf-pipe-row:hover .rf-pipe-arrow { animation-duration: 0.7s; }
.rf-pipe-node:hover { transform: translateY(-6px) scale(1.05) !important; box-shadow: 0 16px 28px -12px rgba(124,58,237,0.55); }
.rf-pipe-node-ic { transition: rotate 0.45s cubic-bezier(0.34,1.56,0.64,1), scale 0.3s ease; }
.rf-pipe-node:hover .rf-pipe-node-ic { rotate: 360deg; scale: 1.25; }

@media (prefers-reduced-motion: reduce) {
  .rf-orbit, .rf-hub, .rf-hub-ring, .rf-pipe-arrow, .rf-sig { animation: none !important; transition: none !important; }
  .rf-hero-right:hover .rf-orbit, .rf-hero-right:hover .rf-orbit .rf-m-card { rotate: 0deg; scale: 1; }
}

@media (prefers-reduced-motion: reduce) {
  /* Thẻ quanh mascot và mascot vẫn trôi nhẹ (chỉ dịch dọc, chậm); hiệu ứng khác tắt. */
  .rf-nav, .rf-hero-left, .rf-hero-right, .rf-trust-wrap,
  .rf-mascot-glow, .rf-branch-pulse {
    animation: none !important;
  }
}
"""
)


def _mascot_reading_svg() -> str:
    """SVG Mascot thỏ trắng quàng khăn tím chấm tròn đọc báo (đồng bộ 1:1 với App Icon, nền trong suốt)."""
    return """
    <svg class="rf-mascot-svg" viewBox="0 0 300 340" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="Readifine Mascot đọc báo">
      <defs>
        <linearGradient id="rfBodyGrad" x1="80" y1="40" x2="220" y2="320" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="70%" stop-color="#FDF7FF"/>
          <stop offset="100%" stop-color="#F5E8FF"/>
        </linearGradient>
        <linearGradient id="rfScarfGrad" x1="75" y1="175" x2="228" y2="235" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#DF99F0"/>
          <stop offset="55%" stop-color="#C77DFF"/>
          <stop offset="100%" stop-color="#9D4EDD"/>
        </linearGradient>
        <linearGradient id="rfPaperLeft" x1="70" y1="200" x2="155" y2="305" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#FAF6EE"/>
          <stop offset="100%" stop-color="#EDE5D5"/>
        </linearGradient>
        <linearGradient id="rfPaperRight" x1="155" y1="195" x2="242" y2="305" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#F4EFE4"/>
          <stop offset="100%" stop-color="#E3DAC8"/>
        </linearGradient>
      </defs>
      <!-- Bóng đổ chân nhẹ -->
      <ellipse cx="152" cy="324" rx="78" ry="11" fill="rgba(109,40,217,0.12)"/>
      <!-- Tai trái & tai phải tròn bầu -->
      <rect x="92" y="26" width="44" height="86" rx="22" transform="rotate(-5 92 26)" fill="url(#rfBodyGrad)" stroke="#E9D5FF" stroke-width="1.5"/>
      <rect x="103" y="40" width="22" height="52" rx="11" transform="rotate(-5 103 40)" fill="#FCE7F3"/>
      <rect x="168" y="30" width="44" height="84" rx="22" transform="rotate(6 168 30)" fill="url(#rfBodyGrad)" stroke="#E9D5FF" stroke-width="1.5"/>
      <rect x="179" y="44" width="22" height="50" rx="11" transform="rotate(6 179 44)" fill="#FCE7F3"/>
      <!-- Đầu & thân liền khối mềm mại -->
      <path d="M78 148 C78 96, 108 78, 152 78 C196 78, 226 96, 226 148 L232 292 C232 310, 214 320, 152 320 C90 320, 72 310, 72 292 Z" fill="url(#rfBodyGrad)" stroke="#E9D5FF" stroke-width="1.6"/>
      <!-- Bụng hồng phấn nhẹ -->
      <ellipse cx="152" cy="268" rx="46" ry="42" fill="#FDF2F8" opacity="0.85"/>
      <!-- Má hồng -->
      <ellipse cx="104" cy="154" rx="10" ry="6" fill="#F9A8D4" opacity="0.52"/>
      <ellipse cx="200" cy="154" rx="10" ry="6" fill="#F9A8D4" opacity="0.52"/>
      <!-- Mắt nâu đỏ ấm áp giống hệt icon -->
      <rect x="116" y="128" width="11" height="22" rx="5.5" transform="rotate(3 116 128)" fill="#6B1D2F"/>
      <circle cx="120" cy="133" r="2.2" fill="#FFFFFF"/>
      <rect x="177" y="130" width="11" height="22" rx="5.5" transform="rotate(3 177 130)" fill="#6B1D2F"/>
      <circle cx="181" cy="135" r="2.2" fill="#FFFFFF"/>
      <!-- Miệng cười mở vui vẻ -->
      <path d="M141 151 Q152 149 163 151 C163 166, 141 166, 141 151 Z" fill="#E05668"/>
      <path d="M144 158 Q152 154 160 158 C158 165, 146 165, 144 158 Z" fill="#FDA4AF"/>
      <!-- Khăn quàng cổ tím lavender họa tiết vòng tròn giống icon -->
      <path d="M74 176 Q152 198 228 176 L232 206 Q152 228 70 206 Z" fill="url(#rfScarfGrad)"/>
      <circle cx="96" cy="193" r="9" stroke="#F3D5FF" stroke-width="3" fill="none" opacity="0.65"/>
      <circle cx="136" cy="201" r="10" stroke="#F3D5FF" stroke-width="3" fill="none" opacity="0.65"/>
      <circle cx="184" cy="199" r="9" stroke="#F3D5FF" stroke-width="3" fill="none" opacity="0.65"/>
      <circle cx="215" cy="190" r="7" stroke="#F3D5FF" stroke-width="2.6" fill="none" opacity="0.65"/>
      <!-- Đuôi khăn rủ bên trái -->
      <path d="M104 196 L94 246 Q112 252 126 245 L130 202 Z" fill="#C074F2"/>
      <circle cx="111" cy="225" r="8" stroke="#F3D5FF" stroke-width="2.6" fill="none" opacity="0.62"/>
      <!-- Tờ báo mở 2 trang cầm trên tay -->
      <g>
        <!-- Trang trái -->
        <path d="M80 206 L154 218 L154 306 L76 292 Z" fill="url(#rfPaperLeft)" stroke="#D6CBB8" stroke-width="1.3"/>
        <rect x="90" y="220" width="24" height="24" rx="3" fill="#CFC5B4"/>
        <line x1="120" y1="224" x2="146" y2="228" stroke="#B8AD9B" stroke-width="3" stroke-linecap="round"/>
        <line x1="120" y1="233" x2="146" y2="237" stroke="#B8AD9B" stroke-width="3" stroke-linecap="round"/>
        <line x1="120" y1="242" x2="144" y2="246" stroke="#B8AD9B" stroke-width="3" stroke-linecap="round"/>
        <line x1="90" y1="255" x2="146" y2="264" stroke="#C5B9A6" stroke-width="2.8" stroke-linecap="round"/>
        <line x1="90" y1="265" x2="146" y2="274" stroke="#C5B9A6" stroke-width="2.8" stroke-linecap="round"/>
        <line x1="90" y1="275" x2="146" y2="284" stroke="#C5B9A6" stroke-width="2.8" stroke-linecap="round"/>
        <line x1="90" y1="285" x2="138" y2="293" stroke="#C5B9A6" stroke-width="2.8" stroke-linecap="round"/>
        <!-- Trang phải -->
        <path d="M154 218 L228 202 L232 290 L154 306 Z" fill="url(#rfPaperRight)" stroke="#CBC0AC" stroke-width="1.3"/>
        <line x1="164" y1="226" x2="218" y2="214" stroke="#B8AD9B" stroke-width="3" stroke-linecap="round"/>
        <line x1="164" y1="235" x2="218" y2="223" stroke="#B8AD9B" stroke-width="3" stroke-linecap="round"/>
        <!-- Khung hình núi nhỏ trên báo giống icon -->
        <path d="M174 246 L216 237 L216 266 L174 275 Z" fill="#D5CBB8"/>
        <path d="M177 272 L191 255 L201 264 L208 256 L214 264 L214 265 L177 273 Z" fill="#AFA38E"/>
        <circle cx="206" cy="246" r="3" fill="#AFA38E"/>
        <line x1="164" y1="285" x2="220" y2="273" stroke="#C2B6A2" stroke-width="2.8" stroke-linecap="round"/>
        <line x1="164" y1="294" x2="214" y2="283" stroke="#C2B6A2" stroke-width="2.8" stroke-linecap="round"/>
      </g>
      <!-- Hai bàn tay tròn trắng ôm mép báo -->
      <ellipse cx="78" cy="254" rx="16" ry="20" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.4"/>
      <ellipse cx="229" cy="250" rx="16" ry="20" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.4"/>
    </svg>
    """


def _mascot_wave_mini_svg() -> str:
    """Mascot thỏ quàng khăn tím vẫy tay ở banner CTA cuối trang."""
    return """
    <svg width="138" height="148" viewBox="0 0 200 210" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <rect x="58" y="14" width="30" height="62" rx="15" transform="rotate(-6 58 14)" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.5"/>
      <rect x="66" y="25" width="14" height="36" rx="7" transform="rotate(-6 66 25)" fill="#FCE7F3"/>
      <rect x="114" y="16" width="30" height="60" rx="15" transform="rotate(6 114 16)" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.5"/>
      <rect x="122" y="27" width="14" height="35" rx="7" transform="rotate(6 122 27)" fill="#FCE7F3"/>
      <path d="M46 106 C46 68, 68 54, 102 54 C136 54, 158 68, 158 106 L162 204 L42 204 Z" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.6"/>
      <rect x="75" y="92" width="8.5" height="17" rx="4.2" fill="#6B1D2F"/>
      <circle cx="78" cy="96" r="1.8" fill="#FFFFFF"/>
      <rect x="120" y="93" width="8.5" height="17" rx="4.2" fill="#6B1D2F"/>
      <circle cx="123" cy="97" r="1.8" fill="#FFFFFF"/>
      <path d="M93 111 Q102 109 111 111 C111 122, 93 122, 93 111 Z" fill="#E05668"/>
      <path d="M43 130 Q102 148 160 130 L163 152 Q102 170 40 152 Z" fill="#C77DFF"/>
      <circle cx="68" cy="144" r="6.5" stroke="#F3D5FF" stroke-width="2.4" fill="none" opacity="0.7"/>
      <circle cx="104" cy="150" r="7" stroke="#F3D5FF" stroke-width="2.4" fill="none" opacity="0.7"/>
      <circle cx="138" cy="144" r="6.5" stroke="#F3D5FF" stroke-width="2.4" fill="none" opacity="0.7"/>
      <path d="M68 148 L60 184 Q74 189 85 183 L88 152 Z" fill="#A855F7"/>
      <!-- Tay trái giơ vẫy chào -->
      <ellipse cx="34" cy="138" rx="14" ry="22" transform="rotate(-28 34 138)" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.5"/>
      <ellipse cx="164" cy="166" rx="13" ry="18" transform="rotate(14 164 166)" fill="#FFFFFF" stroke="#E9D5FF" stroke-width="1.5"/>
    </svg>
    """


def _landing_body_markup(cta_href: str, form_action: str = "") -> str:
    icon_uri = get_app_icon_data_uri()
    brand_img = (
        f'<img class="rf-brand-icon" src="{icon_uri}" alt="Readifine icon" />'
        if icon_uri
        else '<span class="rf-brand-icon" style="display:inline-flex;align-items:center;justify-content:center;background:#7c3aed;color:#fff;">🔎</span>'
    )
    mini_img = (
        f'<img class="rf-badge-mini-icon" src="{icon_uri}" alt="" />'
        if icon_uri
        else '<span style="color:#7c3aed">●</span>'
    )

    return f"""
<div class="rf-shell">
  <div class="rf-hero-backdrop">
    <svg class="rf-constellation" viewBox="0 0 560 460" fill="none" aria-hidden="true">
      <g stroke="rgba(124,58,237,0.22)" stroke-width="1">
        <line x1="290" y1="54" x2="392" y2="96"/>
        <line x1="392" y1="96" x2="488" y2="52"/>
        <line x1="392" y1="96" x2="438" y2="196"/>
        <line x1="438" y1="196" x2="528" y2="162"/>
        <line x1="290" y1="54" x2="334" y2="168"/>
        <line x1="334" y1="168" x2="438" y2="196"/>
        <line x1="438" y1="196" x2="486" y2="306"/>
      </g>
      <circle cx="290" cy="54" r="3.5" fill="rgba(124,58,237,0.35)"/>
      <circle cx="392" cy="96" r="4.5" fill="rgba(124,58,237,0.45)"/>
      <circle cx="488" cy="52" r="3" fill="rgba(124,58,237,0.35)"/>
      <circle cx="438" cy="196" r="4" fill="rgba(139,92,246,0.42)"/>
      <circle cx="528" cy="162" r="3.5" fill="rgba(139,92,246,0.32)"/>
      <circle cx="334" cy="168" r="3.5" fill="rgba(124,58,237,0.35)"/>
    </svg>

    <div class="rf-container">
      <nav class="rf-nav">
        <a class="rf-brand" href="{cta_href}" target="_self">
          {brand_img}
          <span>Readifine</span>
        </a>
        <div class="rf-nav-links">
          <a href="#rf-architecture">Kiến trúc 2 luồng</a>
          <a href="#rf-pipeline">Pipeline 5 Model</a>
          <a href="{cta_href}" target="_self">Thử nghiệm</a>
          <a href="#rf-start">Thực nghiệm</a>
        </div>
        <a class="rf-btn-purple" href="{cta_href}" target="_self">
          <span>Bắt đầu vào dự án</span>
          <span aria-hidden="true">→</span>
        </a>
      </nav>

      <section class="rf-hero-grid">
        <div class="rf-hero-left">
          <div class="rf-badge-pill">
            {mini_img}
            <span>Automated Vietnamese News Fact-Checking</span>
          </div>

          <h1 class="rf-hero-h1">
            Kiểm Chứng Tin Tức<br/>
            Tiếng Việt Với <span class="rf-gradient-text">Bằng<br/>Chứng Đa Nguồn Mở</span>
          </h1>

          <p class="rf-hero-lead">
            Phân tích độ chính xác Logic nội tại &amp; Đối chiếu Real-time thời gian thực với 5 nguồn báo chí uy tín bằng NLP và AI.
          </p>

          <form class="rf-search-card rf-liquid-glass" action="{form_action}" method="get" target="_self">
            <input type="hidden" name="mode" value="app" />
            <div class="rf-search-row">
              <input class="rf-url-input" type="text" name="url" placeholder="Dán URL bài báo (VnExpress, Thanh Niên, Tuổi Trẻ...)" autocomplete="off" />
              <button class="rf-btn-purple" type="submit">Kiểm chứng ngay</button>
            </div>
            <div class="rf-search-toggles">
              <div class="rf-toggle-group">
                <span class="rf-toggle-item"><span class="rf-check-dot">✓</span>Kiểm tra Logic</span>
                <span class="rf-toggle-item"><span class="rf-switch-pill"></span>Xác thực Real-time</span>
              </div>
              <a class="rf-quick-enter" href="{cta_href}" target="_self">Mở bài mẫu 1-Click →</a>
            </div>
          </form>
        </div>

        <div class="rf-hero-right">
          <div class="rf-mascot-glow"></div>

          <div class="rf-orbit">
          <div class="rf-m-card rf-m-card-f1 rf-liquid-glass">
            <div class="rf-m-num">78.3%</div>
            <div class="rf-m-lbl">Macro-F1 trên<br/>ViFactCheck</div>
          </div>

          <div class="rf-m-card rf-m-card-lat rf-liquid-glass">
            <div class="rf-m-lbl">Độ trễ Local</div>
            <div class="rf-m-num" style="font-size:var(--rf-fs-h3);">&lt; 2.4 giây</div>
          </div>

          <div class="rf-m-card rf-m-card-chk rf-liquid-glass">
            <span style="width:24px;height:24px;border-radius:50%;background:#10b981;color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;">✓</span>
            <div>
              <div style="height:6px;width:62px;border-radius:4px;background:#c4b5fd;margin-bottom:5px;"></div>
              <div style="height:5px;width:44px;border-radius:4px;background:#ddd6fe;"></div>
            </div>
          </div>

          <div class="rf-m-card rf-m-card-mod rf-liquid-glass">
            <div class="rf-m-num" style="font-size:var(--rf-fs-h3);">5 Model</div>
            <div class="rf-m-lbl">NLP mã<br/>nguồn mở</div>
          </div>

          </div>

          {_mascot_reading_svg()}
        </div>
      </section>

      <div class="rf-trust-wrap">
        <div class="rf-trust-title">Xây dựng trên các mô hình &amp; bộ chuẩn NLP Tiếng Việt mã nguồn mở</div>
        <div class="rf-trust-pills">
          <span class="rf-eco-pill">🤗 Hugging Face</span>
          <span class="rf-eco-pill"><span style="color:#7c3aed">✦</span> Gemini Grounding</span>
          <span class="rf-eco-pill"><span style="color:#10b981">✓</span> ViFactCheck</span>
          <span class="rf-eco-pill"><span style="color:#6d28d9">❖</span> BAAI / bge-m3</span>
          <span class="rf-eco-pill"><span style="color:#ea580c">🔥</span> PyTorch 3.12</span>
        </div>
      </div>
    </div>
  </div>

  <div id="rf-architecture" class="rf-body-section">
    <h2 class="rf-sec-heading">Minh Bạch Từ Tín Hiệu Nội Tại<br/>Đến Xác Thực Chéo Bên Ngoài</h2>
    <p class="rf-sec-desc">
      Không phán xét cảm tính "% thật / giả" — mỗi chỉ số đều gắn với mô hình NLP cụ thể, đoạn bằng chứng gốc và đường dẫn kiểm chứng được.
    </p>

    <div class="rf-flows-grid">
      <!-- Card Trái: Luồng 1 -->
      <article class="rf-flow-card">
        <div>
          <h3 class="rf-flow-card-title"><span>Luồng 1:</span> Kiểm Tra Logic Nội Tại</h3>
          <div class="rf-f1-inner">
            <div class="rf-f1-list">
              <div class="rf-f1-item">
                <span class="rf-f1-item-left"><span class="rf-f1-icon">T</span>Nhất quán Tiêu đề ↔ Nội dung</span>
                <span style="color:#94a3b8">›</span>
              </div>
              <div class="rf-f1-item">
                <span class="rf-f1-item-left"><span class="rf-f1-icon">🔍</span>Thực thể &amp; Nguồn trích dẫn</span>
                <span style="color:#94a3b8">›</span>
              </div>
              <div class="rf-f1-item">
                <span class="rf-f1-item-left"><span class="rf-f1-icon">✒️</span>Văn phong, TF-IDF &amp; Số liệu</span>
                <span style="color:#94a3b8">›</span>
              </div>
            </div>

            <div class="rf-f1-chart-card">
              <div>
                <div class="rf-f1-score">0.783</div>
                <div class="rf-f1-score-lbl">Macro-F1 (ViFactCheck)</div>
              </div>
              <svg viewBox="0 0 160 66" width="100%" height="64" fill="none">
                <defs>
                  <linearGradient id="rfPurpArea" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stop-color="#8b5cf6" stop-opacity="0.32"/>
                    <stop offset="100%" stop-color="#8b5cf6" stop-opacity="0.0"/>
                  </linearGradient>
                </defs>
                <path d="M6 56 Q 32 42, 52 46 T 98 28 T 150 14 L 150 62 L 6 62 Z" fill="url(#rfPurpArea)"/>
                <path d="M6 56 Q 32 42, 52 46 T 98 28 T 150 14" stroke="#7c3aed" stroke-width="2.6" stroke-linecap="round"/>
                <circle cx="150" cy="14" r="4.5" fill="#7c3aed" stroke="#ffffff" stroke-width="2"/>
              </svg>
            </div>
          </div>
        </div>

        <div class="rf-powered">
          <span class="rf-powered-lbl">Powered by:</span>
          <span class="rf-pow-chip">🤗 mDeBERTa-v3</span>
          <span class="rf-pow-chip">🤗 ELECTRA NER</span>
          <span class="rf-pow-chip">📐 BoW · TF-IDF · VSM</span>
        </div>
      </article>

      <!-- Card Phải: Luồng 2 -->
      <article class="rf-flow-card">
        <div>
          <h3 class="rf-flow-card-title"><span>Luồng 2:</span> Đối Chiếu Chéo 5 Nguồn Real-time</h3>
          <svg viewBox="0 0 470 176" width="100%" height="174" fill="none" style="margin-bottom:8px;">
            <!-- Khối tách claim bên trái -->
            <rect x="4" y="54" width="142" height="68" rx="12" fill="#faf8ff" stroke="#ddd6fe" stroke-width="1.3"/>
            <text x="16" y="77" fill="#1e293b" font-size="11" font-weight="700">Tách nhận định</text>
            <text x="16" y="93" fill="#475569" font-size="10.5" font-weight="600">nguyên tử từ bài</text>
            <text x="16" y="109" fill="#7c3aed" font-size="10.5" font-weight="700">báo gốc (Claims)</text>

            <!-- Đường dẫn tới nút trung tâm -->
            <line x1="146" y1="88" x2="188" y2="88" stroke="#8b5cf6" stroke-width="2"/>
            <!-- 5 nhánh cong Bézier + hiệu ứng xung ánh sáng chạy nhẹ -->
            <path d="M224 88 C 258 88, 266 20, 304 20" stroke="#ddd6fe" stroke-width="1.8"/>
            <path d="M224 88 C 258 88, 266 54, 304 54" stroke="#ddd6fe" stroke-width="1.8"/>
            <path d="M224 88 L 304 88" stroke="#ddd6fe" stroke-width="1.8"/>
            <path d="M224 88 C 258 88, 266 122, 304 122" stroke="#ddd6fe" stroke-width="1.8"/>
            <path d="M224 88 C 258 88, 266 156, 304 156" stroke="#ddd6fe" stroke-width="1.8"/>

            <path class="rf-branch-pulse" d="M224 88 C 258 88, 266 20, 304 20" stroke="#7c3aed" stroke-width="1.8"/>
            <path class="rf-branch-pulse" d="M224 88 C 258 88, 266 54, 304 54" stroke="#7c3aed" stroke-width="1.8"/>
            <path class="rf-branch-pulse" d="M224 88 L 304 88" stroke="#7c3aed" stroke-width="1.8"/>
            <path class="rf-branch-pulse" d="M224 88 C 258 88, 266 122, 304 122" stroke="#7c3aed" stroke-width="1.8"/>
            <path class="rf-branch-pulse" d="M224 88 C 258 88, 266 156, 304 156" stroke="#7c3aed" stroke-width="1.8"/>

            <circle class="rf-sig" r="3.2" fill="#7c3aed"><animateMotion dur="2.20s" begin="0.0s" repeatCount="indefinite" path="M224 88 C 258 88, 266 20, 304 20"/></circle>
<circle class="rf-sig" r="3.2" fill="#7c3aed"><animateMotion dur="2.55s" begin="0.4s" repeatCount="indefinite" path="M224 88 C 258 88, 266 54, 304 54"/></circle>
<circle class="rf-sig" r="3.2" fill="#7c3aed"><animateMotion dur="2.90s" begin="0.8s" repeatCount="indefinite" path="M224 88 L 304 88"/></circle>
<circle class="rf-sig" r="3.2" fill="#7c3aed"><animateMotion dur="3.25s" begin="1.2s" repeatCount="indefinite" path="M224 88 C 258 88, 266 122, 304 122"/></circle>
<circle class="rf-sig" r="3.2" fill="#7c3aed"><animateMotion dur="3.60s" begin="1.6s" repeatCount="indefinite" path="M224 88 C 258 88, 266 156, 304 156"/></circle>
            <!-- Nút tròn trung tâm -->
            <circle class="rf-hub-ring" cx="206" cy="88" r="20" fill="none" stroke="#a78bfa" stroke-width="2"/>
            <circle class="rf-hub" cx="206" cy="88" r="20" fill="#7c3aed"/>
            <rect x="199" y="79" width="14" height="18" rx="2.5" stroke="#ffffff" stroke-width="1.8"/>
            <line x1="202" y1="84" x2="210" y2="84" stroke="#ffffff" stroke-width="1.5"/>
            <line x1="202" y1="89" x2="210" y2="89" stroke="#ffffff" stroke-width="1.5"/>

            <!-- 5 Thẻ nguồn báo & điểm số bên phải -->
<g class="rf-src">
            <rect x="304" y="7" width="160" height="26" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
            <text x="316" y="24" fill="#0f172a" font-size="11" font-weight="700">📰 VnExpress</text>
            <text x="452" y="24" text-anchor="end" fill="#059669" font-size="11" font-weight="800">0.92</text>
</g>

<g class="rf-src">
            <rect x="304" y="41" width="160" height="26" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
            <text x="316" y="58" fill="#0f172a" font-size="11" font-weight="700">📰 Tuổi Trẻ / Dân Trí</text>
            <text x="452" y="58" text-anchor="end" fill="#059669" font-size="11" font-weight="800">0.89</text>
</g>

<g class="rf-src">
            <rect x="304" y="75" width="160" height="26" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
            <text x="316" y="92" fill="#0f172a" font-size="11" font-weight="700">✦ Gemini Grounding</text>
            <text x="452" y="92" text-anchor="end" fill="#059669" font-size="11" font-weight="800">0.86</text>
</g>

<g class="rf-src">
            <rect x="304" y="109" width="160" height="26" rx="8" fill="#f8fafc" stroke="#e2e8f0"/>
            <text x="316" y="126" fill="#0f172a" font-size="11" font-weight="700">❖ BAAI bge-m3</text>
            <text x="452" y="126" text-anchor="end" fill="#059669" font-size="11" font-weight="800">0.84</text>
</g>

<g class="rf-src">
            <rect x="304" y="143" width="160" height="26" rx="8" fill="#faf5ff" stroke="#d8b4fe"/>
            <text x="316" y="160" fill="#5b21b6" font-size="11" font-weight="800">🔀 Cross-Encoder</text>
            <text x="452" y="160" text-anchor="end" fill="#7c3aed" font-size="11" font-weight="800">0.95</text>
</g>
          </svg>
        </div>

        <div class="rf-powered">
          <span class="rf-powered-lbl">Powered by:</span>
          <span class="rf-pow-chip"><span style="color:#7c3aed">✦</span> Gemini Grounding</span>
          <span class="rf-pow-chip"><span style="color:#6d28d9">❖</span> BAAI bge-m3</span>
          <span class="rf-pow-chip"><span style="color:#7c3aed">🔀</span> Cross-Encoder NLI</span>
        </div>
      </article>
    </div>

    <!-- Dải 5 Model Hugging Face nối tiếp bằng mũi tên -->
    <div id="rf-pipeline" class="rf-pipe-card">
      <div class="rf-pipe-top">
        <div class="rf-pipe-heading">Chuỗi 5 Model Hugging Face Mã Nguồn Mở (Chạy trên Colab T4 &amp; Local)</div>
        <div class="rf-pipe-tags">
          <span class="rf-pipe-tag">Tách rời module</span>
          <span class="rf-pipe-tag">Thay nóng qua .env</span>
        </div>
      </div>

      <div class="rf-pipe-row">
        <div class="rf-pipe-node">
          <div class="rf-pipe-node-ic">📄</div>
          <div class="rf-pipe-node-title">Tóm tắt bài báo</div>
          <div class="rf-pipe-node-sub">ViT5 Summary</div>
        </div>
        <div class="rf-pipe-arrow">→</div>
        <div class="rf-pipe-node">
          <div class="rf-pipe-node-ic">👥</div>
          <div class="rf-pipe-node-title">Thực thể &amp; Nguồn</div>
          <div class="rf-pipe-node-sub">ELECTRA NER</div>
        </div>
        <div class="rf-pipe-arrow">→</div>
        <div class="rf-pipe-node">
          <div class="rf-pipe-node-ic">🧊</div>
          <div class="rf-pipe-node-title">Dense Embedding</div>
          <div class="rf-pipe-node-sub">BAAI/bge-m3</div>
        </div>
        <div class="rf-pipe-arrow">→</div>
        <div class="rf-pipe-node">
          <div class="rf-pipe-node-ic">🔀</div>
          <div class="rf-pipe-node-title">Cross-Encoder</div>
          <div class="rf-pipe-node-sub">Reranker v2-m3</div>
        </div>
        <div class="rf-pipe-arrow">→</div>
        <div class="rf-pipe-node">
          <div class="rf-pipe-node-ic">&lt;/&gt;</div>
          <div class="rf-pipe-node-title">Suy luận NLI</div>
          <div class="rf-pipe-node-sub">mDeBERTa-v3</div>
        </div>
      </div>
    </div>

    <!-- Banner CTA cuối trang kèm Mascot vẫy tay -->
    <div id="rf-start" class="rf-cta-banner">
      <div class="rf-cta-mascot-wrap">
        {_mascot_wave_mini_svg()}
      </div>
      <div class="rf-cta-content">
        <h3>Sẵn sàng kiểm chứng một bài báo tiếng Việt?</h3>
        <p>Dán URL hoặc văn bản bài báo để chạy đồng thời cả hai luồng phân tích &amp; xem biểu đồ giải phẫu ngữ nghĩa ngay trong không gian làm việc Readifine.</p>
        <form class="rf-cta-form" action="{form_action}" method="get" target="_self">
          <input type="hidden" name="mode" value="app" />
          <input class="rf-url-input" type="text" name="url" placeholder="Dán URL bài báo (VnExpress, Thanh Niên, Tuổi Trẻ...)" autocomplete="off" />
          <button class="rf-btn-purple" type="submit">Bắt đầu kiểm chứng miễn phí →</button>
        </form>
      </div>
    </div>
  </div>
</div>
"""


def build_streamlit_landing_html(cta_href: str = "?mode=app") -> str:
    """Sinh HTML cho `st.markdown(..., unsafe_allow_html=True)` không chứa thụt lề 4 dấu cách."""
    chrome_reset = """
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
  display: none !important;
}
html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
  width: 100% !important;
  max-width: 100% !important;
  padding: 0 !important;
  margin: 0 !important;
  background: #ffffff !important;
}
[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"],
.block-container,
[data-testid="stVerticalBlock"],
[data-testid="stElementContainer"],
[data-testid="stMarkdown"],
[data-testid="stMarkdownContainer"] {
  width: 100% !important;
  max-width: 100% !important;
  padding: 0 !important;
  margin: 0 !important;
}
"""
    raw = f"{FONT_LINK_HTML}\n<style>{LANDING_CSS}\n{chrome_reset}</style>\n{_landing_body_markup(cta_href, form_action='')}"
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    return "\n".join(lines)


def build_standalone_landing_html(cta_href: str = "http://localhost:8501/?mode=app") -> str:
    """Sinh file HTML độc lập (`web/index.html`) mở trực tiếp bằng trình duyệt."""
    icon_uri = get_app_icon_data_uri()
    fav_tag = f'<link rel="icon" type="image/png" href="{icon_uri}" />' if icon_uri else ""
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Readifine — Kiểm chứng tin tức tiếng Việt đa nguồn mở</title>
  {fav_tag}
  {FONT_LINK_HTML}
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      scroll-behavior: smooth;
      background: #ffffff;
    }}
    {LANDING_CSS}
  </style>
</head>
<body>
{_landing_body_markup(cta_href, form_action="http://localhost:8501/")}
</body>
</html>
"""
