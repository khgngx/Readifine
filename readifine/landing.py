# ruff: noqa: E501
"""Landing page phong cách Minimal + Liquid Glass cho Readifine.

Cung cấp cả:
- `build_streamlit_landing_html()`: nhúng trực tiếp vào DOM của Streamlit (`app.py`),
  đã loại bỏ thụt đầu dòng >= 4 dấu cách và dòng trống để Markdown không biến thẻ HTML
  thành khối `<pre><code>`.
- `build_standalone_landing_html()`: trang HTML độc lập (`web/index.html`).
"""

from __future__ import annotations

FONT_LINK_HTML = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
    'family=JetBrains+Mono:wght@500;600&family=Manrope:wght@400;500;600;700;800&display=swap">'
)

LANDING_CSS = """
:root {
  --rf-ink: #0b132b;
  --rf-ink-soft: #1e293b;
  --rf-muted: #52607a;
  --rf-muted-light: #7b8ba5;
  --rf-cobalt: #1d4ed8;
  --rf-cobalt-deep: #1e3a8a;
  --rf-sky-1: #9ec0ff;
  --rf-sky-2: #c9ddff;
  --rf-sky-3: #eaf2ff;
  --rf-surface: #ffffff;
  --rf-glass-bg: linear-gradient(135deg, rgba(255,255,255,0.76) 0%, rgba(255,255,255,0.44) 52%, rgba(232,242,255,0.58) 100%);
  --rf-glass-border: rgba(255, 255, 255, 0.86);
  --rf-glass-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.98),
    inset 0 -1px 2px rgba(147, 184, 255, 0.28),
    0 18px 42px -14px rgba(29, 78, 216, 0.16),
    0 4px 12px -2px rgba(15, 23, 42, 0.05);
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
  background:
    radial-gradient(ellipse 92% 520px at 50% -60px, rgba(146, 184, 255, 0.72) 0%, rgba(201, 221, 255, 0.45) 46%, rgba(255, 255, 255, 0) 78%),
    linear-gradient(180deg, #dce9ff 0%, #eef4ff 22%, #f9fbff 46%, #ffffff 100%);
  overflow: hidden;
  padding: 24px 20px 72px;
}

/* Refractive light rays inspired by liquid glass */
.rf-ray-one {
  position: absolute;
  top: -140px;
  left: -80px;
  width: 480px;
  height: 520px;
  background: linear-gradient(135deg, rgba(255,255,255,0.68) 0%, rgba(255,255,255,0.12) 55%, rgba(255,255,255,0) 75%);
  transform: rotate(-18deg);
  pointer-events: none;
  filter: blur(2px);
}

.rf-ray-two {
  position: absolute;
  top: 60px;
  right: -120px;
  width: 420px;
  height: 420px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(126, 172, 255, 0.34) 0%, rgba(191, 219, 254, 0) 70%);
  pointer-events: none;
  filter: blur(18px);
}

.rf-container {
  position: relative;
  z-index: 2;
  max-width: 1120px;
  margin: 0 auto;
}

/* Liquid Glass utility */
.rf-liquid-glass {
  background: var(--rf-glass-bg);
  backdrop-filter: blur(22px) saturate(185%);
  -webkit-backdrop-filter: blur(22px) saturate(185%);
  border: 1px solid var(--rf-glass-border);
  box-shadow: var(--rf-glass-shadow);
}

/* Top Navbar */
.rf-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 18px 12px 22px;
  border-radius: 999px;
  margin: 0 auto 56px;
  max-width: 1040px;
}

.rf-brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-weight: 800;
  font-size: 17px;
  letter-spacing: -0.02em;
  color: var(--rf-ink);
  text-decoration: none !important;
}

.rf-brand-mark {
  width: 30px;
  height: 30px;
  border-radius: 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(145deg, #1d4ed8 0%, #3b82f6 100%);
  color: #ffffff;
  box-shadow: inset 0 1px 1px rgba(255,255,255,0.55), 0 6px 14px -4px rgba(29,78,216,0.5);
}

.rf-nav-links {
  display: flex;
  align-items: center;
  gap: 28px;
}

.rf-nav-links a {
  font-size: 13.5px;
  font-weight: 600;
  color: #334155 !important;
  text-decoration: none !important;
  transition: color 0.18s ease;
}

.rf-nav-links a:hover {
  color: var(--rf-cobalt) !important;
}

/* Buttons */
.rf-btn-dark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 11px 22px;
  border-radius: 999px;
  background: linear-gradient(180deg, #16203a 0%, #0b1120 100%);
  color: #ffffff !important;
  font-size: 13.5px;
  font-weight: 700;
  letter-spacing: -0.01em;
  text-decoration: none !important;
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.32),
    0 12px 24px -8px rgba(11, 19, 43, 0.48),
    0 2px 6px rgba(11, 19, 43, 0.18);
  transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease;
  cursor: pointer;
}

.rf-btn-dark:hover {
  transform: translateY(-1.5px);
  box-shadow:
    inset 0 1px 1px rgba(255, 255, 255, 0.42),
    0 16px 30px -8px rgba(29, 78, 216, 0.44),
    0 4px 10px rgba(11, 19, 43, 0.22);
  color: #ffffff !important;
}

.rf-btn-dark-lg {
  padding: 14px 28px;
  font-size: 15px;
}

.rf-btn-glass {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 24px;
  border-radius: 999px;
  font-size: 14.5px;
  font-weight: 700;
  color: var(--rf-ink) !important;
  text-decoration: none !important;
  transition: transform 0.2s ease, background 0.2s ease;
}

.rf-btn-glass:hover {
  transform: translateY(-1.5px);
  color: var(--rf-cobalt) !important;
}

/* Hero Section */
.rf-hero {
  position: relative;
  text-align: center !important;
  padding: 16px 16px 52px;
  max-width: 1140px;
  margin: 0 auto !important;
}

.rf-pill-tag {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--rf-cobalt-deep);
  margin-bottom: 20px;
}

.rf-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--rf-cobalt);
  box-shadow: 0 0 0 3px rgba(29, 78, 216, 0.16);
}

.rf-hero-title {
  font-size: clamp(34px, 4.4vw, 52px) !important;
  line-height: 1.13 !important;
  font-weight: 800 !important;
  letter-spacing: -0.035em !important;
  color: var(--rf-ink) !important;
  text-align: center !important;
  margin: 0 auto 20px !important;
  padding: 0 !important;
  max-width: 640px !important;
}

.rf-accent-inline {
  color: var(--rf-cobalt-deep);
  display: inline-flex;
  align-items: baseline;
  gap: 10px;
}

.rf-bars-icon {
  display: inline-flex;
  align-items: flex-end;
  gap: 3px;
  height: 34px;
  transform: translateY(2px);
}

.rf-bars-icon span {
  display: inline-block;
  width: 6px;
  border-radius: 3px;
  background: linear-gradient(180deg, #3b82f6 0%, #1d4ed8 100%);
}

.rf-hero-sub {
  font-size: 16px !important;
  line-height: 1.62 !important;
  font-weight: 500 !important;
  color: var(--rf-muted) !important;
  text-align: center !important;
  max-width: 560px !important;
  margin: 0 auto 32px !important;
}

.rf-cta-wrap {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.rf-curved-arrow {
  position: absolute;
  left: -82px;
  top: -18px;
  width: 64px;
  height: 54px;
  opacity: 0.62;
  pointer-events: none;
}

/* Floating tilted Liquid-Glass metric cards (left & right of hero) */
.rf-float-card {
  position: absolute;
  width: 172px;
  padding: 15px 17px;
  border-radius: 20px;
  text-align: left;
  transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}

.rf-float-left {
  left: 0;
  top: 92px;
  transform: rotate(-7.5deg);
}

.rf-float-left:hover {
  transform: rotate(-3deg) translateY(-4px);
}

.rf-float-right {
  right: 0;
  top: 116px;
  transform: rotate(7deg);
}

.rf-float-right:hover {
  transform: rotate(3deg) translateY(-4px);
}

.rf-float-num {
  font-size: 27px;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--rf-ink);
  line-height: 1.1;
  margin-bottom: 4px;
}

.rf-float-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--rf-muted);
  line-height: 1.35;
  margin-bottom: 10px;
}

.rf-float-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 9px;
  border-radius: 999px;
  background: rgba(29, 78, 216, 0.1);
  color: var(--rf-cobalt-deep);
  font-family: 'JetBrains Mono', monospace;
  font-size: 10.5px;
  font-weight: 600;
}

/* Ecosystem Trust Strip */
.rf-trust {
  text-align: center;
  padding: 26px 12px 64px;
}

.rf-trust-caption {
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.02em;
  color: var(--rf-muted-light);
  margin-bottom: 18px;
}

.rf-trust-logos {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 32px;
}

.rf-logo-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 14.5px;
  font-weight: 800;
  letter-spacing: -0.02em;
  color: #334155;
  opacity: 0.86;
}

.rf-logo-badge {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 800;
}

/* Section 2: 3 Bento Cards */
.rf-section {
  padding: 12px 0 48px;
  text-align: center !important;
}

.rf-sec-title {
  font-size: clamp(28px, 3.4vw, 38px) !important;
  line-height: 1.18 !important;
  font-weight: 800 !important;
  letter-spacing: -0.03em !important;
  color: var(--rf-ink) !important;
  text-align: center !important;
  margin: 0 auto 14px !important;
  padding: 0 !important;
  max-width: 620px !important;
}

.rf-sec-sub {
  font-size: 15px !important;
  line-height: 1.6 !important;
  color: var(--rf-muted) !important;
  text-align: center !important;
  max-width: 560px !important;
  margin: 0 auto 40px !important;
}

.rf-bento-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 22px;
  text-align: left;
}

.rf-bento-card {
  border-radius: 24px;
  padding: 12px 12px 24px;
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(219, 231, 255, 0.95);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 1),
    0 18px 40px -18px rgba(15, 23, 42, 0.08),
    0 2px 8px rgba(15, 23, 42, 0.03);
  transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
}

.rf-bento-card:hover {
  transform: translateY(-4px);
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 1),
    0 24px 48px -16px rgba(29, 78, 216, 0.16),
    0 4px 12px rgba(15, 23, 42, 0.05);
}

.rf-bento-visual {
  position: relative;
  height: 196px;
  border-radius: 16px;
  overflow: hidden;
  margin-bottom: 20px;
  background: linear-gradient(180deg, #9dbdff 0%, #c8dcff 48%, #eef4ff 82%, #ffffff 100%);
  border: 1px solid rgba(255, 255, 255, 0.78);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 18px;
}

/* Visual 1: Stacked Liquid-Glass Signal Pills */
.rf-stack-pills {
  display: flex;
  flex-direction: column;
  gap: 10px;
  width: 100%;
  max-width: 248px;
}

.rf-mini-pill {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 9px 13px;
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.84);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.92);
  box-shadow: 0 8px 18px -8px rgba(29, 78, 216, 0.22);
  font-size: 11.5px;
  font-weight: 700;
  color: var(--rf-ink);
}

.rf-mini-pill-left {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.rf-status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.rf-mini-score {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10.5px;
  font-weight: 600;
  color: var(--rf-cobalt-deep);
  background: rgba(29, 78, 216, 0.1);
  padding: 2px 7px;
  border-radius: 999px;
}

/* Visual 2: Metric Chart Header */
.rf-chart-box {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 4px 6px;
}

.rf-chart-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.rf-chart-val {
  font-size: 19px;
  font-weight: 800;
  letter-spacing: -0.02em;
  color: var(--rf-ink);
}

.rf-chart-sub {
  font-size: 10.5px;
  font-weight: 600;
  color: #3b4e6b;
}

.rf-chart-tag {
  padding: 3px 9px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid rgba(255, 255, 255, 0.95);
  color: #047857;
  font-family: 'JetBrains Mono', monospace;
  font-size: 10px;
  font-weight: 700;
}

.rf-bento-body {
  padding: 0 10px;
}

.rf-bento-title {
  font-size: 18px;
  font-weight: 800;
  letter-spacing: -0.02em;
  color: var(--rf-ink);
  margin: 0 0 8px;
}

.rf-bento-desc {
  font-size: 13.8px;
  line-height: 1.6;
  color: var(--rf-muted);
  margin: 0;
}

/* Pipeline 5-Model Liquid Glass Ribbon */
.rf-pipeline-strip {
  margin-top: 28px;
  padding: 24px 26px;
  border-radius: 24px;
  background: linear-gradient(135deg, rgba(235, 243, 255, 0.72) 0%, rgba(255, 255, 255, 0.86) 100%);
  border: 1px solid rgba(205, 223, 255, 0.9);
  box-shadow: 0 14px 36px -18px rgba(29, 78, 216, 0.14);
}

.rf-pipe-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 18px;
}

.rf-pipe-title {
  font-size: 15px;
  font-weight: 800;
  color: var(--rf-ink);
}

.rf-pipe-steps {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
}

.rf-pipe-step {
  padding: 13px 14px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.86);
  border: 1px solid rgba(255, 255, 255, 0.96);
  box-shadow: 0 6px 16px -8px rgba(15, 23, 42, 0.08);
  text-align: left;
}

.rf-pipe-idx {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10.5px;
  font-weight: 700;
  color: var(--rf-cobalt);
  margin-bottom: 4px;
}

.rf-pipe-name {
  font-size: 13px;
  font-weight: 800;
  color: var(--rf-ink);
  margin-bottom: 3px;
}

.rf-pipe-model {
  font-family: 'JetBrains Mono', monospace;
  font-size: 10.5px;
  color: var(--rf-muted);
  word-break: break-word;
}

/* Bottom Liquid Glass CTA Card */
.rf-bottom-cta {
  margin-top: 44px;
  padding: 40px 32px;
  border-radius: 28px;
  text-align: center;
  background:
    radial-gradient(circle at 50% 0%, rgba(156, 192, 255, 0.55) 0%, rgba(235, 243, 255, 0.4) 58%, rgba(255, 255, 255, 0.85) 100%);
  border: 1px solid rgba(255, 255, 255, 0.92);
  box-shadow:
    inset 0 1px 2px rgba(255, 255, 255, 0.96),
    0 24px 52px -20px rgba(29, 78, 216, 0.2);
}

.rf-bottom-cta h3 {
  font-size: clamp(22px, 3vw, 30px) !important;
  font-weight: 800 !important;
  letter-spacing: -0.025em !important;
  color: var(--rf-ink) !important;
  text-align: center !important;
  margin: 0 auto 10px !important;
}

.rf-bottom-cta p {
  font-size: 14.5px !important;
  color: var(--rf-muted) !important;
  text-align: center !important;
  max-width: 520px !important;
  margin: 0 auto 22px !important;
}

@media (max-width: 1100px) {
  .rf-float-card, .rf-curved-arrow {
    display: none;
  }
}

@media (max-width: 900px) {
  .rf-nav-links {
    display: none;
  }
  .rf-bento-grid {
    grid-template-columns: 1fr;
  }
  .rf-pipe-steps {
    grid-template-columns: 1fr 1fr;
  }
}
"""


def _landing_body_markup(cta_href: str) -> str:
    return f"""
<div class="rf-shell">
  <div class="rf-ray-one"></div>
  <div class="rf-ray-two"></div>
  <div class="rf-container">
    <nav class="rf-nav rf-liquid-glass">
      <a class="rf-brand" href="{cta_href}" target="_self">
        <span class="rf-brand-mark">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="7"></circle>
            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
          </svg>
        </span>
        <span>Readifine</span>
      </a>
      <div class="rf-nav-links">
        <a href="#rf-architecture">Kiến trúc 2 luồng</a>
        <a href="#rf-pipeline">Pipeline 5 Model</a>
        <a href="#rf-start">Thực nghiệm</a>
      </div>
      <a class="rf-btn-dark" href="{cta_href}" target="_self">Bắt đầu vào dự án</a>
    </nav>

    <section class="rf-hero">
      <div class="rf-float-card rf-float-left rf-liquid-glass">
        <div class="rf-float-num">78.3%</div>
        <div class="rf-float-label">Macro-F1 kiểm chứng trên ViFactCheck</div>
        <span class="rf-float-chip">● 1.447 mẫu test</span>
      </div>

      <div class="rf-float-card rf-float-right rf-liquid-glass">
        <div class="rf-float-num">5 Model</div>
        <div class="rf-float-label">Chuỗi NLP mã nguồn mở nối tiếp</div>
        <span class="rf-float-chip">⚡ HF + Gemini</span>
      </div>

      <div class="rf-pill-tag rf-liquid-glass">
        <span class="rf-dot"></span>
        <span>Automated Vietnamese News Fact-Checking</span>
      </div>

      <h1 class="rf-hero-title">
        Kiểm Chứng Tin Tức<br/>
        Tiếng Việt Với
        <span class="rf-accent-inline">
          <span class="rf-bars-icon" aria-hidden="true">
            <span style="height:13px;opacity:0.55"></span>
            <span style="height:21px;opacity:0.78"></span>
            <span style="height:30px"></span>
          </span>
          <span>Bằng Chứng</span>
        </span><br/>
        Đa Nguồn Mở
      </h1>

      <p class="rf-hero-sub">
        Dán một đường dẫn VnExpress, Thanh Niên hay Tuổi Trẻ — Readifine đồng thời đo tín hiệu logic nội tại bằng mô hình Hugging Face và đối chiếu từng nhận định với 5 nguồn báo độc lập.
      </p>

      <div class="rf-cta-wrap">
        <svg class="rf-curved-arrow" viewBox="0 0 80 64" fill="none">
          <path d="M8 8 C 14 40, 40 50, 68 48" stroke="#475569" stroke-width="1.6" stroke-dasharray="4 4" stroke-linecap="round"/>
          <path d="M61 42 L 70 48 L 62 55" stroke="#475569" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <a class="rf-btn-dark rf-btn-dark-lg" href="{cta_href}" target="_self">
          <span>Bắt đầu vào dự án</span>
          <span aria-hidden="true">→</span>
        </a>
        <a class="rf-btn-glass rf-liquid-glass" href="#rf-architecture">
          <span>Xem kiến trúc NLP</span>
        </a>
      </div>
    </section>

    <div class="rf-trust">
      <div class="rf-trust-caption">Xây dựng trên các mô hình &amp; bộ chuẩn NLP tiếng Việt mã nguồn mở</div>
      <div class="rf-trust-logos">
        <span class="rf-logo-item"><span class="rf-logo-badge" style="background:#fef3c7;color:#b45309">🤗</span>Hugging Face</span>
        <span class="rf-logo-item"><span class="rf-logo-badge" style="background:#dbeafe;color:#1d4ed8">✦</span>Gemini Grounding</span>
        <span class="rf-logo-item"><span class="rf-logo-badge" style="background:#dcfce7;color:#047857">✓</span>ViFactCheck</span>
        <span class="rf-logo-item"><span class="rf-logo-badge" style="background:#ede9fe;color:#6d28d9">◈</span>BAAI / bge-m3</span>
        <span class="rf-logo-item"><span class="rf-logo-badge" style="background:#fee2e2;color:#b91c1c">⚡</span>PyTorch 3.12</span>
      </div>
    </div>

    <section id="rf-architecture" class="rf-section">
      <div class="rf-pill-tag rf-liquid-glass">
        <span class="rf-dot"></span>
        <span>Kiến trúc 2 luồng độc lập</span>
      </div>
      <h2 class="rf-sec-title">Minh Bạch Từ Tín Hiệu Nội Tại<br/>Đến Xác Thực Chéo Bên Ngoài</h2>
      <p class="rf-sec-sub">
        Không phán xét cảm tính "% thật / giả" — mỗi chỉ số đều gắn với mô hình NLP cụ thể, đoạn bằng chứng gốc và đường dẫn kiểm chứng được.
      </p>

      <div class="rf-bento-grid">
        <article class="rf-bento-card">
          <div class="rf-bento-visual">
            <div class="rf-stack-pills">
              <div class="rf-mini-pill">
                <span class="rf-mini-pill-left"><span class="rf-status-dot" style="background:#10b981"></span>Tiêu đề ↔ Nội dung (NLI)</span>
                <span class="rf-mini-score">0.91</span>
              </div>
              <div class="rf-mini-pill">
                <span class="rf-mini-pill-left"><span class="rf-status-dot" style="background:#3b82f6"></span>Thực thể &amp; Dẫn nguồn (NER)</span>
                <span class="rf-mini-score">0.85</span>
              </div>
              <div class="rf-mini-pill">
                <span class="rf-mini-pill-left"><span class="rf-status-dot" style="background:#f59e0b"></span>Văn phong &amp; Số liệu</span>
                <span class="rf-mini-score">1.00</span>
              </div>
            </div>
          </div>
          <div class="rf-bento-body">
            <h3 class="rf-bento-title">Luồng 1 · Kiểm tra Logic Nội tại</h3>
            <p class="rf-bento-desc">
              Đo suy luận ngôn ngữ tự nhiên (NLI) giữa tiêu đề và thân bài bằng mDeBERTa-v3, kết hợp ELECTRA NER tiếng Việt để kiểm tra chủ thể, dẫn nguồn và mức độ trung tính.
            </p>
          </div>
        </article>

        <article class="rf-bento-card">
          <div class="rf-bento-visual">
            <div class="rf-chart-box">
              <div class="rf-chart-top">
                <div>
                  <div class="rf-chart-val">0.783 Macro-F1</div>
                  <div class="rf-chart-sub">ViFactCheck · 1.447 mẫu</div>
                </div>
                <span class="rf-chart-tag">Fine-tunable</span>
              </div>
              <svg viewBox="0 0 260 110" width="100%" height="112" fill="none">
                <defs>
                  <linearGradient id="rfArea" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stop-color="#1d4ed8" stop-opacity="0.28"/>
                    <stop offset="100%" stop-color="#1d4ed8" stop-opacity="0.0"/>
                  </linearGradient>
                </defs>
                <line x1="12" y1="92" x2="248" y2="92" stroke="rgba(30,58,138,0.12)" stroke-width="1"/>
                <line x1="12" y1="56" x2="248" y2="56" stroke="rgba(30,58,138,0.10)" stroke-dasharray="3 3" stroke-width="1"/>
                <path d="M16 84 L 74 68 L 130 62 L 188 38 L 242 18 L 242 92 L 16 92 Z" fill="url(#rfArea)"/>
                <path d="M16 84 L 74 68 L 130 62 L 188 38 L 242 18" stroke="#1e3a8a" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
                <circle cx="188" cy="38" r="4" fill="#ffffff" stroke="#1d4ed8" stroke-width="2.4"/>
                <circle cx="242" cy="18" r="5" fill="#1d4ed8" stroke="#ffffff" stroke-width="2"/>
              </svg>
            </div>
          </div>
          <div class="rf-bento-body">
            <h3 class="rf-bento-title">Định lượng &amp; Fine-tune Tiếng Việt</h3>
            <p class="rf-bento-desc">
              Chuẩn hóa sẵn 6 bộ dữ liệu (ViFactCheck, ViNLI, ViWikiFC, XNLI-vi, ReINTEL, PhoNER) cùng hệ thống đo Accuracy, Macro-F1 và ma trận nhầm lẫn trước/sau huấn luyện.
            </p>
          </div>
        </article>

        <article class="rf-bento-card">
          <div class="rf-bento-visual">
            <svg viewBox="0 0 260 170" width="100%" height="164" fill="none">
              <line x1="130" y1="86" x2="54" y2="36" stroke="#3b82f6" stroke-width="1.6" stroke-opacity="0.55"/>
              <line x1="130" y1="86" x2="208" y2="36" stroke="#3b82f6" stroke-width="1.6" stroke-opacity="0.55"/>
              <line x1="130" y1="86" x2="44" y2="122" stroke="#3b82f6" stroke-width="1.6" stroke-opacity="0.55"/>
              <line x1="130" y1="86" x2="216" y2="122" stroke="#3b82f6" stroke-width="1.6" stroke-opacity="0.55"/>
              <line x1="130" y1="86" x2="130" y2="148" stroke="#3b82f6" stroke-width="1.6" stroke-opacity="0.55"/>
              <circle cx="130" cy="86" r="22" fill="#1d4ed8"/>
              <text x="130" y="90" text-anchor="middle" fill="#ffffff" font-size="10.5" font-weight="800">Claim</text>
              <rect x="20" y="20" width="68" height="26" rx="8" fill="rgba(255,255,255,0.9)" stroke="#ffffff"/>
              <text x="54" y="37" text-anchor="middle" fill="#0b132b" font-size="9.5" font-weight="700">VnExpress</text>
              <rect x="174" y="20" width="68" height="26" rx="8" fill="rgba(255,255,255,0.9)" stroke="#ffffff"/>
              <text x="208" y="37" text-anchor="middle" fill="#0b132b" font-size="9.5" font-weight="700">Tuổi Trẻ</text>
              <rect x="12" y="108" width="64" height="26" rx="8" fill="rgba(255,255,255,0.9)" stroke="#ffffff"/>
              <text x="44" y="125" text-anchor="middle" fill="#0b132b" font-size="9.5" font-weight="700">Dân Trí</text>
              <rect x="184" y="108" width="64" height="26" rx="8" fill="rgba(255,255,255,0.9)" stroke="#ffffff"/>
              <text x="216" y="125" text-anchor="middle" fill="#0b132b" font-size="9.5" font-weight="700">SGGP</text>
              <rect x="96" y="136" width="68" height="24" rx="8" fill="rgba(255,255,255,0.9)" stroke="#ffffff"/>
              <text x="130" y="152" text-anchor="middle" fill="#047857" font-size="9.5" font-weight="800">✓ 5 Nguồn</text>
            </svg>
          </div>
          <div class="rf-bento-body">
            <h3 class="rf-bento-title">Luồng 2 · Đối chiếu Chéo 5 Nguồn</h3>
            <p class="rf-bento-desc">
              Tách nhận định nguyên tử, thu thập 5 bài báo liên quan thời gian thực và phán định song song giữa Gemini với pipeline mã nguồn mở bge-m3 + Reranker + NLI.
            </p>
          </div>
        </article>
      </div>

      <div id="rf-pipeline" class="rf-pipeline-strip">
        <div class="rf-pipe-head">
          <div class="rf-pipe-title">Chuỗi 5 Model Hugging Face Mã Nguồn Mở (Chạy trên Colab T4 &amp; Local)</div>
          <span class="rf-float-chip">Tách rời module · Thay nóng qua .env</span>
        </div>
        <div class="rf-pipe-steps">
          <div class="rf-pipe-step">
            <div class="rf-pipe-idx">01 · SUMMARIZE</div>
            <div class="rf-pipe-name">Tóm tắt bài báo</div>
            <div class="rf-pipe-model">VietAI/vit5-base-vietnews</div>
          </div>
          <div class="rf-pipe-step">
            <div class="rf-pipe-idx">02 · NER</div>
            <div class="rf-pipe-name">Thực thể &amp; Nguồn</div>
            <div class="rf-pipe-model">NlpHUST/ner-vietnamese-electra</div>
          </div>
          <div class="rf-pipe-step">
            <div class="rf-pipe-idx">03 · RETRIEVE</div>
            <div class="rf-pipe-name">Dense Embedding</div>
            <div class="rf-pipe-model">BAAI/bge-m3</div>
          </div>
          <div class="rf-pipe-step">
            <div class="rf-pipe-idx">04 · RERANK</div>
            <div class="rf-pipe-name">Cross-Encoder</div>
            <div class="rf-pipe-model">BAAI/bge-reranker-v2-m3</div>
          </div>
          <div class="rf-pipe-step">
            <div class="rf-pipe-idx">05 · VERIFY</div>
            <div class="rf-pipe-name">Suy luận NLI</div>
            <div class="rf-pipe-model">mDeBERTa-v3-base-xnli</div>
          </div>
        </div>
      </div>

      <div id="rf-start" class="rf-bottom-cta">
        <h3>Sẵn sàng kiểm chứng một bài báo tiếng Việt?</h3>
        <p>Dán URL hoặc văn bản bài báo để chạy đồng thời cả hai luồng phân tích ngay trong không gian làm việc Readifine.</p>
        <a class="rf-btn-dark rf-btn-dark-lg" href="{cta_href}" target="_self">
          <span>Bắt đầu vào dự án</span>
          <span aria-hidden="true">→</span>
        </a>
      </div>
    </section>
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
    raw = f"{FONT_LINK_HTML}\n<style>{LANDING_CSS}\n{chrome_reset}</style>\n{_landing_body_markup(cta_href)}"
    # Xóa khoảng trắng đầu dòng và dòng trống để Markdown parser không biến HTML thành code block.
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    return "\n".join(lines)


def build_standalone_landing_html(cta_href: str = "http://localhost:8501/?mode=app") -> str:
    """Sinh file HTML độc lập (`web/index.html`) mở trực tiếp bằng trình duyệt."""
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Readifine — Kiểm chứng tin tức tiếng Việt đa nguồn mở</title>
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
{_landing_body_markup(cta_href)}
</body>
</html>
"""
