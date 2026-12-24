# ruff: noqa: E501
"""Thang kích thước dùng chung cho trang giới thiệu & trang phân tích, kèm CSS của trang phân tích.

Muốn chữ to/nhỏ hơn, bo góc nhiều/ít hơn: chỉ sửa `SCALE_CSS`, cả hai trang đổi theo cùng tỉ lệ.
"""

from __future__ import annotations

# --- 1. Thang kích thước chung cho CẢ HAI trang -------------------------------------------------
SCALE_CSS = """
:root {
  --rf-fs-display: 44px;
  --rf-fs-h1: 28px;
  --rf-fs-h2: 21px;
  --rf-fs-h3: 16.5px;
  --rf-fs-lead: 15px;
  --rf-fs-title: 14.4px;
  --rf-fs-body: 13.4px;
  --rf-fs-ui: 13.2px;
  --rf-fs-small: 12.2px;
  --rf-fs-micro: 11.5px;
  --rf-content: 1120px;
  --rf-ctl: 40px;
  --rf-ctl-lg: 44px;
  --rf-r-lg: 22px;
  --rf-r-md: 16px;
  --rf-r-sm: 12px;
}
"""

# --- 2. Bảng màu trang phân tích, lấy từ logo -----------------------------------------------------
INDIGO, VIOLET, VIOLET_MID, ORCHID, PINK = "#4848ad", "#5f4fb2", "#735ac4", "#8962cb", "#a957c9"
INK, MUTED, BORDER, TINT = "#1e1b4b", "#4c556e", "#e6daf3", "#f6f0fc"
OK, OK_TEXT = "#18a37f", "#0b6b52"
WARN, WARN_TEXT = "#e09a1f", "#8a5200"
BAD, BAD_TEXT = "#e2556c", "#a31d3a"
NEUTRAL, LILAC, TRACK = "#bdb3d3", "#c78adb", "#e7ddf5"

_ARROW_LEFT = (
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' "
    "stroke='%23fff' stroke-width='2.8' stroke-linecap='round' stroke-linejoin='round'%3E"
    "%3Cpath d='M19 12H5M11 6l-6 6 6 6'/%3E%3C/svg%3E\")"
)

# Icon thỏ trắng lật trang báo thay cho hình người đạp xe mặc định của Streamlit
_BUNNY_STATUS_SVG = (
    "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40' fill='none'%3E"
    "%3Crect width='40' height='40' rx='10' fill='%23ffffff'/%3E"
    "%3Crect x='11' y='3' width='6' height='12' rx='3' fill='%23ffffff' stroke='%23cbb8ea' stroke-width='1.4'/%3E"
    "%3Crect x='23' y='4' width='6' height='11' rx='3' fill='%23ffffff' stroke='%23cbb8ea' stroke-width='1.4'/%3E"
    "%3Crect x='9' y='11' width='22' height='19' rx='9' fill='%23ffffff' stroke='%23cbb8ea' stroke-width='1.4'/%3E"
    "%3Ccircle cx='16' cy='18' r='1.6' fill='%234c1d3d'%3E%3Canimate attributeName='cx' values='15.2;16.8;15.2' dur='1.4s' repeatCount='indefinite'/%3E%3C/circle%3E"
    "%3Ccircle cx='24' cy='18' r='1.6' fill='%234c1d3d'%3E%3Canimate attributeName='cx' values='23.2;24.8;23.2' dur='1.4s' repeatCount='indefinite'/%3E%3C/circle%3E"
    "%3Cpath d='M9 22Q20 26 31 22L31 26Q20 30 9 26Z' fill='%23b77ce6'/%3E"
    "%3Cpath d='M7 25L20 27V37L7 35Z' fill='%23faf8fd' stroke='%238962cb' stroke-width='1.3'/%3E"
    "%3Cpath d='M20 27L33 25V35L20 37Z' fill='%23f4eefb' stroke='%238962cb' stroke-width='1.3'/%3E"
    "%3Cg%3E%3Cpath d='M20 27L33 25V35L20 37Z' fill='%23ffffff' stroke='%235f4fb2' stroke-width='1.3'/%3E"
    "%3CanimateTransform attributeName='transform' type='scale' values='1 1;0.08 1;-1 1' keyTimes='0;0.5;1' dur='1.1s' repeatCount='indefinite' additive='sum'/%3E"
    "%3C/g%3E%3C/svg%3E\")"
)

APP_CSS = (
    SCALE_CSS
    + """
:root {
  --rf-indigo: #4848ad; --rf-violet: #5f4fb2; --rf-pink: #a957c9;
  --rf-ink: #1e1b4b; --rf-ink-2: #2b2559; --rf-muted: #4c556e;
  --rf-line: #e6daf3; --rf-line-2: #d9c9ee; --rf-tint: #f6f0fc;
  --rf-grad: linear-gradient(135deg, #735ac4 0%, #4848ad 100%);
  --rf-shadow: 0 14px 30px -20px rgba(72, 72, 173, 0.38), 0 1px 2px rgba(72, 72, 173, 0.06);
  --rf-ring: 0 0 0 3px rgba(169, 87, 201, 0.35);
}
/* Khung trang */
[data-testid="stAppViewContainer"] { background: #fef9f7; }
[data-testid="stMain"] { background: linear-gradient(180deg, #e9e1f8 0, #f7effb 260px, #fef9f7 640px); }
[data-testid="stHeader"] { background: rgba(252, 249, 255, 0.92); backdrop-filter: blur(10px); border-bottom: 1px solid rgba(230, 218, 243, 0.8); }
[data-testid="stHeader"] button { font-size: var(--rf-fs-ui); font-weight: 600; color: var(--rf-ink-2); }
[data-testid="stMainBlockContainer"] { max-width: calc(var(--rf-content) + 10rem); margin-inline: auto; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { font-size: var(--rf-fs-body); line-height: 1.6; }
[data-testid="stMarkdownContainer"] code { font-size: 0.9em; font-weight: 500; border-radius: 5px; }
[data-testid="stMarkdownContainer"] strong, [data-testid="stCaptionContainer"] strong { font-weight: 800; }
[data-testid="stCaptionContainer"] p { font-size: var(--rf-fs-ui); font-weight: 500; color: var(--rf-muted); }
[data-testid="stCaptionContainer"] code { font-size: 11.8px; }
[data-testid="stCaptionContainer"] { opacity: 1; color: var(--rf-muted); }
[data-testid="stMain"] h3 { font-size: var(--rf-fs-h2); line-height: 1.24; font-weight: 800; letter-spacing: -0.025em; color: var(--rf-ink); text-wrap: pretty; }
[data-testid="stMain"] hr { border-color: var(--rf-line); }
.rf-sub { margin-bottom: 14px; font-size: var(--rf-fs-title); line-height: 1.45; font-weight: 800; letter-spacing: -0.01em; color: var(--rf-ink); }
.rf-sub-2 { min-height: 42px; }
.rf-sub code { font-family: 'JetBrains Mono', monospace; font-size: 0.86em; font-weight: 500; color: var(--rf-indigo); background: var(--rf-tint); border-radius: 5px; padding: 1px 5px; }

/* Nút bấm & ô nhập */
.stButton button { min-height: var(--rf-ctl); border-radius: var(--rf-r-sm); border: 1px solid var(--rf-line-2); background: #ffffff; color: var(--rf-ink-2); box-shadow: var(--rf-shadow); transition: background 0.15s, border-color 0.15s, box-shadow 0.15s, transform 0.15s; }
.stButton button p { font-size: var(--rf-fs-ui); font-weight: 700; line-height: 1.4; white-space: normal; }
.stButton button:hover { background: var(--rf-tint); border-color: #b99be3; color: var(--rf-indigo); }
.stButton button:focus-visible { box-shadow: var(--rf-ring); border-color: var(--rf-pink); outline: none; }
.stButton button[data-testid="stBaseButton-primary"] { border: 0; padding-inline: 18px; background: var(--rf-grad); color: #ffffff; box-shadow: 0 10px 20px -10px rgba(72, 72, 173, 0.75), inset 0 1px 0 rgba(255, 255, 255, 0.35); }
.stButton button[data-testid="stBaseButton-primary"]:hover { color: #ffffff; transform: translateY(-1px); box-shadow: 0 14px 24px -10px rgba(72, 72, 173, 0.85), inset 0 1px 0 rgba(255, 255, 255, 0.35); }
[data-testid="stWidgetLabel"] p { font-size: var(--rf-fs-ui); font-weight: 600; color: var(--rf-ink-2); }
[data-testid="stTextInputRootElement"], [data-testid="stTextAreaRootElement"] { border: 1.5px solid #d3c2ec; border-radius: var(--rf-r-sm); background: #ffffff; }
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stTextAreaRootElement"]:focus-within { border-color: var(--rf-violet); box-shadow: var(--rf-ring); }
.stTextInput input, .stTextArea textarea { font-size: var(--rf-fs-body); background: #ffffff; color: var(--rf-ink); }
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color: #6d6890; opacity: 1; }

/* Khung gập/mở, hộp thông báo */
[data-testid="stExpander"] details { background: #ffffff; border: 1px solid var(--rf-line); border-radius: 14px; box-shadow: var(--rf-shadow); overflow: hidden; }
[data-testid="stExpander"] summary { min-height: 38px; color: var(--rf-ink-2); }
[data-testid="stExpander"] details[open] > summary { background: var(--rf-tint); }
[data-testid="stExpander"] summary:hover { background: var(--rf-tint); color: var(--rf-indigo); }
[data-testid="stExpander"] summary p { font-size: var(--rf-fs-ui); font-weight: 700; }
[data-testid="stExpander"] summary [data-testid="stIconMaterial"] { color: var(--rf-violet); }
[data-testid="stAlertContainer"] { border-radius: var(--rf-r-md); border: 1px solid transparent; }
[data-testid="stAlertContainer"] p { font-size: var(--rf-fs-body); }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) { background: #f1eafb; border-color: #ddcff2; color: #3a3a86; }
[data-testid="stAlertContentInfo"] [data-testid="stMarkdownContainer"] { color: #3a3a86; }
[data-testid="stAlertContentInfo"] code { background: #ffffff; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { background: #fff6e3; border-color: #f3d79a; color: #7a4a00; }
[data-testid="stAlertContentWarning"] [data-testid="stMarkdownContainer"] { color: #7a4a00; }
[data-testid="stAlertContentWarning"] code { background: transparent; color: #7a4a00; padding-inline: 0; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { background: #fdecef; border-color: #f6bfca; }
[data-testid="stAlertContentError"] [data-testid="stMarkdownContainer"] { color: #a31d3a; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { background: #e5f6f0; border-color: #b2e0d0; }
[data-testid="stAlertContentSuccess"] [data-testid="stMarkdownContainer"] { color: #0b6b52; }

/* Thanh bên */
[data-testid="stSidebar"] { border-right: 1px solid var(--rf-line); }
[data-testid="stSidebar"] h2 { font-size: var(--rf-fs-h3); font-weight: 800; letter-spacing: -0.02em; color: var(--rf-ink); }
[data-testid="stSidebar"] h3 { font-size: 15.5px; font-weight: 800; letter-spacing: -0.02em; color: var(--rf-ink); }
[data-testid="stSidebar"] [data-testid="stAlertContainer"] { border-radius: 14px; }
[data-testid="stSidebar"] [data-testid="stAlertContainer"] p { font-size: var(--rf-fs-ui); font-weight: 700; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { font-size: 12.4px; line-height: 1.55; overflow-wrap: anywhere; }
[data-testid="stSidebar"] hr { margin: 2px 0 0; }
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] strong { color: var(--rf-ink-2); }
[data-testid="stSidebar"] [data-testid="stCheckbox"] p { font-size: 12.4px; font-weight: 600; line-height: 1.5; color: var(--rf-ink-2); }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] { scrollbar-width: thin; scrollbar-color: #d9c9ee transparent; }
.st-key-rf_back button { position: relative; min-height: 42px; padding: 5px 44px; border-radius: 999px; box-shadow: 0 8px 18px -12px rgba(72, 72, 173, 0.45); color: var(--rf-indigo); }
.st-key-rf_back button::before { content: ""; position: absolute; left: 5px; top: 50%; width: 30px; height: 30px; transform: translateY(-50%); border-radius: 50%; background: __ARROW__ center / 15px no-repeat, var(--rf-grad); transition: transform 0.2s; }
.st-key-rf_back button:hover::before { transform: translate(-1px, -50%) scale(1.06); }

/* Lịch sử phân tích: vòng điểm + nhãn màu theo kết quả đối chiếu */
[class*="st-key-hist_"] { --ring: #a99bcf; --ring-ink: #54468f; --ring-bg: #f1ecfa; --ring-track: #e2d9f1; --pct: 0; --num: "–"; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:has(> [class*="st-key-hist_"]) { gap: 8px; }
[class*="st-key-hist_"] button { min-height: 64px; padding: 6px 10px 6px 9px; border-radius: 16px; border-color: var(--rf-line); justify-content: flex-start; gap: 11px; box-shadow: 0 8px 18px -14px rgba(72, 72, 173, 0.45); }
[class*="st-key-hist_"] button:hover { background: #ffffff; border-color: #b99be3; box-shadow: 0 12px 22px -12px rgba(72, 72, 173, 0.55); }
[class*="st-key-hist_"] button::before { content: var(--num); flex: none; box-sizing: border-box; width: 42px; height: 42px; display: grid; place-items: center; border-radius: 50%; font-size: var(--rf-fs-title); font-weight: 800; color: var(--ring-ink); background: radial-gradient(closest-side, var(--ring-bg) 79%, transparent 80%), conic-gradient(var(--ring) calc(var(--pct) * 1%), var(--ring-track) 0); }
[class*="st-key-hist_"] button > div, [class*="st-key-hist_"] button span, [class*="st-key-hist_"] button [data-testid="stMarkdownContainer"] { min-width: 0; flex: 1 1 auto; text-align: left; justify-content: flex-start; }
[class*="st-key-hist_"] button p { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; white-space: normal; }
[class*="st-key-hist_"] button p strong { display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; overflow: hidden; font-size: 12.1px; line-height: 1.38; font-weight: 700; color: var(--rf-ink); overflow-wrap: anywhere; }
[class*="st-key-hist_"] button p em { font-style: normal; flex: none; display: inline-flex; align-items: center; min-height: 19px; padding: 0 9px; border-radius: 999px; font-size: 11.2px; font-weight: 800; color: var(--ring-ink); background: var(--ring-bg); }

[class*="st-key-hist_"][data-stale="true"], [data-stale="true"] [class*="st-key-hist_"] { opacity: 1 !important; }

/* Dải đầu trang */
.rf-wb-banner { position: relative; overflow: hidden; box-sizing: border-box; padding: 21px 25px 20px; border-radius: var(--rf-r-lg); background: linear-gradient(100deg, #314db9 0%, #5f4fb2 40%, #8962cb 76%, #b071dc 100%); box-shadow: 0 20px 38px -22px rgba(72, 72, 173, 0.7); }
.rf-wb-banner > svg { position: absolute; inset: 0; width: 100%; height: 100%; }
.rf-wb-banner > div { position: relative; }
.rf-wb-title { display: flex; align-items: center; gap: 10px; font-size: var(--rf-fs-h2); line-height: 1.3; font-weight: 800; letter-spacing: -0.025em; color: #ffffff; }
.rf-wb-title img { flex: none; width: 32px; height: 32px; border-radius: 9px; box-shadow: 0 0 0 2px rgba(255, 255, 255, 0.55); }
[data-testid="stMarkdownContainer"] p.rf-wb-sub { margin: 5px 0 11px; font-size: var(--rf-fs-body); font-weight: 500; color: #ffffff; }
.rf-wb-badges { display: flex; flex-wrap: wrap; gap: 8px; }
.rf-wb-chip { display: inline-flex; align-items: center; min-height: 30px; padding: 0 13px; border-radius: 999px; background: #ffffff; color: var(--rf-indigo); font-size: 12px; font-weight: 700; }

/* Vòng tiến độ cạnh nút Deploy + khung tiến trình */
.st-key-rf_ring { position: absolute; width: 0; height: 0; overflow: visible; }
.rf-ring { position: fixed; top: 0; right: 138px; z-index: 999991; height: 60px; display: flex; align-items: center; gap: 10px; pointer-events: none; }
.rf-ring::after { content: ""; width: 1px; height: 24px; margin-left: 8px; background: var(--rf-line); }
/* Nút Stop của Streamlit (chỉ hiện lúc đang chạy) dời sang trái & thay hình người đạp xe bằng chú thỏ đọc báo nền trắng. */
[data-testid="stStatusWidget"] { position: fixed; top: 13px; right: 336px; display: flex; align-items: center; gap: 6px; padding: 3px 10px 3px 4px; border-radius: 999px; background: #ffffff; border: 1px solid var(--rf-line); box-shadow: var(--rf-shadow); }
[data-testid="stStatusWidget"] > div > svg, [data-testid="stStatusWidget"] img { display: none !important; }
[data-testid="stStatusWidget"]::before { content: ""; display: inline-block; width: 28px; height: 28px; flex: none; border-radius: 8px; background: __BUNNY__ center / contain no-repeat #ffffff; }
.rf-ring-txt { text-align: right; line-height: 1.3; white-space: nowrap; }
.rf-ring-txt b { display: block; font-size: 12.4px; font-weight: 800; color: var(--rf-ink); }
.rf-ring-txt span { display: block; font-size: var(--rf-fs-micro); font-weight: 600; color: var(--rf-muted); }
.rf-ring svg { display: block; width: 42px; height: 42px; flex: none; font-family: Manrope, sans-serif; }
.rf-run { margin-bottom: 16px; background: #ffffff; border: 1px solid var(--rf-line); border-radius: 20px; box-shadow: var(--rf-shadow); overflow: hidden; }
.rf-run-stage { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; padding: 18px 20px 10px; background: #ffffff; text-align: center; border-bottom: 1px solid #f3ecf9; }
.rf-bunny-loader { width: 148px; height: 128px; display: block; overflow: visible; }
.rf-bunny-body { transform-origin: 90px 110px; animation: rfBunnyRead 2.2s ease-in-out infinite; }
.rf-bunny-eyes { animation: rfEyeScan 1.6s ease-in-out infinite; }
.rf-page-flip { transform-box: view-box; transform-origin: 90px 121px; animation: rfPageFlip 1.35s cubic-bezier(0.45, 0.05, 0.55, 0.95) infinite; }
.rf-paw-right { transform-box: fill-box; transform-origin: center; animation: rfPawFlip 1.35s ease-in-out infinite; }
.rf-run-paper-name b { display: block; font-size: 15px; font-weight: 800; letter-spacing: -0.015em; color: var(--rf-ink); }
.rf-run-paper-name span { display: block; margin-top: 2px; font-size: var(--rf-fs-small); font-weight: 600; color: var(--rf-violet); }
@keyframes rfBunnyRead { 0%, 100% { transform: translateY(0px) rotate(0deg); } 50% { transform: translateY(-2.5px) rotate(-0.8deg); } }
@keyframes rfEyeScan { 0%, 100% { transform: translateX(-2px); } 50% { transform: translateX(2.5px); } }
@keyframes rfPageFlip {
  0% { transform: scaleX(1) skewY(0deg); opacity: 1; }
  45% { transform: scaleX(0.06) skewY(-7deg); opacity: 0.95; }
  55% { transform: scaleX(-0.06) skewY(7deg); opacity: 0.95; }
  92% { transform: scaleX(-1) skewY(0deg); opacity: 0.85; }
  100% { transform: scaleX(-1) skewY(0deg); opacity: 0; }
}
@keyframes rfPawFlip {
  0%, 100% { transform: translate(0px, 0px); }
  35% { transform: translate(-6px, -4px) rotate(-10deg); }
  65% { transform: translate(0px, 0px); }
}
.rf-run-head { display: flex; align-items: center; gap: 10px; min-height: 40px; box-sizing: border-box; padding: 8px 16px; background: var(--rf-tint); font-size: var(--rf-fs-ui); font-weight: 700; color: var(--rf-ink-2); }
.rf-run-body { padding: 16px 18px 12px; }
.rf-run-bar { height: 8px; margin-bottom: 10px; border-radius: 999px; background: #ebe3f6; overflow: hidden; }
.rf-run-bar i { display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, #5f4fb2, #a957c9); }
.rf-run-step { display: flex; align-items: center; gap: 12px; padding: 7px 0; font-size: var(--rf-fs-ui); font-weight: 600; color: var(--rf-ink); }
.rf-run-step > span:nth-child(2) { flex: 1; min-width: 0; }
.rf-run-step small { display: block; font-size: var(--rf-fs-small); font-weight: 500; color: var(--rf-muted); }
.rf-run-step em { flex: none; font-style: normal; font-size: var(--rf-fs-small); font-weight: 700; color: var(--rf-muted); }
.rf-run-dot { flex: none; box-sizing: border-box; width: 24px; height: 24px; display: grid; place-items: center; border-radius: 50%; border: 2px solid var(--rf-line-2); }
.rf-run-ok .rf-run-dot { border: 0; background: #e2f6ee; color: #0b7a58; }
.rf-run-ok em { color: #0b7a58; }
.rf-run-now em { color: var(--rf-indigo); }
.rf-spin { box-sizing: border-box; border-radius: 50%; border: 3px solid #e4d9f3; border-top-color: #5f4fb2; animation: rfSpin 1s linear infinite; }
.rf-run-head .rf-spin { width: 16px; height: 16px; border-width: 2.5px; flex: none; }
.rf-run-wait { color: var(--rf-muted); }
@keyframes rfSpin { to { transform: rotate(360deg); } }

/* Tiêu đề bài báo & 4 chỉ số */
.rf-art-card { box-sizing: border-box; padding: 20px 25px 22px; margin: 8px 0 16px; border-radius: var(--rf-r-lg); background: #ffffff; border: 1px solid var(--rf-line); box-shadow: var(--rf-shadow); }
.rf-art-kicker { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; margin-bottom: 8px; font-size: var(--rf-fs-small); font-weight: 700; color: var(--rf-violet); }
.rf-art-kicker a { color: var(--rf-indigo) !important; }
[data-testid="stMarkdownContainer"] h2.rf-art-headline { margin: 0; padding: 0; font-size: var(--rf-fs-h1); line-height: 1.24; font-weight: 800; letter-spacing: -0.028em; color: var(--rf-ink); text-wrap: balance; }
.rf-kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin-bottom: 16px; }
.rf-kpi-card { box-sizing: border-box; min-height: 94px; padding: 13px 17px 12px; border-radius: 18px; background: linear-gradient(160deg, #ffffff 40%, #f6f0fc 100%); border: 1px solid var(--rf-line); box-shadow: var(--rf-shadow); }
.rf-kpi-label { font-size: var(--rf-fs-small); line-height: 1.4; font-weight: 700; color: var(--rf-muted); }
.rf-kpi-val { margin: 4px 0 3px; font-size: var(--rf-fs-h2); line-height: 1.2; font-weight: 800; letter-spacing: -0.03em; color: var(--rf-ink); }
.rf-kpi-note { font-size: var(--rf-fs-small); line-height: 1.45; font-weight: 600; color: var(--rf-muted); }

/* Các thẻ (tab): thẻ con trong khung nhập, và 4 thẻ chính chia đều cả thanh */
.stTabs [data-testid="stTab"] p { font-size: var(--rf-fs-ui); font-weight: 700; }
.stTabs [data-testid="stTab"] { color: var(--rf-muted); }
.stTabs [data-testid="stTab"][aria-selected="true"] { color: var(--rf-indigo); }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) { display: grid; grid-template-columns: repeat(4, minmax(150px, 1fr)); gap: 0; width: 100%; overflow-x: auto; scrollbar-width: none; }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) > [data-testid="stTab"] { box-sizing: border-box; height: auto; min-height: 50px; margin: 0; padding: 5px 8px 4px; display: flex; align-items: center; justify-content: center; text-align: center; border-radius: 12px 12px 0 0; color: #334155; }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) > [data-testid="stTab"] p { line-height: 1.4; font-weight: 600; white-space: normal; }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) .react-aria-SelectionIndicator { display: none; }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) > [data-testid="stTab"] p span { display: block; font-size: var(--rf-fs-micro) !important; font-weight: 600; opacity: 0.88; }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) > [data-testid="stTab"]:hover { background: rgba(255, 255, 255, 0.6); color: var(--rf-indigo); }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) > [data-testid="stTab"][aria-selected="true"] { color: var(--rf-indigo); background: linear-gradient(180deg, rgba(169, 87, 201, 0) 0%, rgba(169, 87, 201, 0.1) 100%); box-shadow: inset 0 -3px 0 var(--rf-pink); }
.st-key-rf_main_tabs [role="tablist"]:has(> [data-testid="stTab"]:nth-child(4)) > [data-testid="stTab"][aria-selected="true"] p { font-weight: 800; }

/* Luồng 1 */
.rf-flow-box { box-sizing: border-box; padding: 18px 20px 20px; border-radius: 20px; background: #ffffff; border: 1px solid var(--rf-line); box-shadow: var(--rf-shadow); }
.rf-flow-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 8px; min-height: 26px; margin-bottom: 14px; }
.rf-flow-box .rf-flow-head { margin-bottom: 0; }
.rf-flow-tag { display: inline-flex; align-items: center; min-height: 26px; padding: 0 12px; border-radius: 999px; font-size: 11.8px; font-weight: 800; letter-spacing: 0.01em; white-space: nowrap; }
.rf-flow-1 { background: #ece8fb; color: #4848ad; }
.rf-flow-2 { background: #fae9f8; color: #8a2fa8; }
.rf-flow-note { font-size: 11.8px; font-weight: 600; color: var(--rf-muted); white-space: nowrap; }
.rf-gauge { display: flex; flex-wrap: wrap; align-items: center; gap: 18px; padding: 20px 4px 12px; }
.rf-gauge svg { flex: none; font-family: Manrope, sans-serif; }
.rf-gauge div { flex: 1 1 150px; font-size: 13px; line-height: 1.62; font-weight: 500; color: #334155; }
.rf-sig-card { box-sizing: border-box; padding: 12px 14px; margin-top: 10px; border-radius: 14px; background: #fcfaff; border: 1px solid var(--rf-line); }
.rf-sig-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.rf-sig-name { font-size: 13px; font-weight: 800; color: var(--rf-ink); }
.rf-sig-meta { font-size: var(--rf-fs-small); font-weight: 700; color: var(--rf-muted); white-space: nowrap; }
.rf-sig-meta b { margin-left: 4px; font-weight: 800; }
.rf-sig-track { height: 8px; margin: 8px 0; border-radius: 999px; background: #ebe3f6; overflow: hidden; }
.rf-sig-fill { height: 100%; border-radius: 999px; }
.rf-sig-exp { font-size: 12.4px; line-height: 1.5; font-weight: 500; color: var(--rf-muted); overflow-wrap: anywhere; }

/* Luồng 2: thẻ nhận định */
.rf-claim-card { --c-line: #ddd3ea; --c-top: #f7f4fb; --c-pill: #5d5672; box-sizing: border-box; margin-bottom: 14px; padding: 16px 18px 18px; border-radius: 18px; background: linear-gradient(180deg, var(--c-top) 0%, #ffffff 90px); border: 1px solid var(--c-line); box-shadow: var(--rf-shadow); }
.rf-claim-supported { --c-line: #b9e4d6; --c-top: #eefaf6; --c-pill: #0b6b52; }
.rf-claim-contradicted { --c-line: #f4c3cc; --c-top: #fff4f5; --c-pill: #a31d3a; }
.rf-claim-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
.rf-claim-no { font-size: 12px; font-weight: 800; color: var(--rf-muted); }
.rf-verdict-pill { display: inline-flex; align-items: center; min-height: 28px; padding: 0 13px; border-radius: 999px; background: var(--c-pill); color: #ffffff; font-size: var(--rf-fs-small); font-weight: 800; }
.rf-claim-text { margin-bottom: 12px; font-size: 13.6px; line-height: 1.55; font-weight: 700; color: var(--rf-ink); }
.rf-claim-ev { padding: 12px 14px; border-radius: 12px; background: #ffffff; border: 1px solid #f1e3ec; font-size: 13px; line-height: 1.6; font-weight: 500; color: #334155; overflow-wrap: anywhere; }
.rf-src-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
.rf-src-chip { display: inline-flex; align-items: center; min-height: 26px; padding: 0 11px; border-radius: 999px; background: var(--rf-tint); border: 1px solid #ddcff2; color: var(--rf-indigo) !important; font-size: 11.8px; font-weight: 700; text-decoration: none !important; }
.rf-src-chip:hover { background: #ebe0f9; }

/* Biểu đồ, bảng, công thức */
[data-testid="stFullScreenFrame"]:has([data-testid="stVegaLiteChart"]), .rf-panel { box-sizing: border-box; background: #ffffff; border: 1px solid var(--rf-line); border-radius: 18px; box-shadow: var(--rf-shadow); }
[data-testid="stFullScreenFrame"]:has([data-testid="stVegaLiteChart"]) { padding: 8px 16px 4px 6px; }
.rf-panel { padding: 16px 16px 10px; border-radius: 20px; text-align: center; }
.rf-panel .rf-sub { margin-bottom: 2px; }
.rf-panel svg { display: block; width: 100%; height: auto; max-height: 300px; font-family: Manrope, sans-serif; }
.rf-cap { font-size: 12.4px; line-height: 1.6; font-weight: 500; color: var(--rf-muted); }
.rf-empty { box-sizing: border-box; margin-bottom: 16px; padding: 16px 18px; border-radius: 16px; background: var(--rf-tint); border: 1px dashed #d3c2ec; font-size: 13px; line-height: 1.6; font-weight: 500; color: var(--rf-muted); }
[data-testid="stDataFrame"] { border-radius: 16px; box-shadow: var(--rf-shadow); }
[data-testid="stMain"] .katex { font-size: 1.12em; color: var(--rf-ink); }

/* Văn bản tô màu */
.rf-annot-legend { display: flex; flex-wrap: wrap; gap: 8px 10px; margin-bottom: 11px; font-size: 13px; line-height: 1.8; }
.rf-annot-box { box-sizing: border-box; padding: 18px 23px; border-radius: 20px; background: #ffffff; border: 1px solid var(--rf-line); box-shadow: var(--rf-shadow); font-size: 14.2px; line-height: 2; font-weight: 500; color: #1f2543; }
[data-testid="stMarkdownContainer"] .rf-annot-box p { font-size: inherit; line-height: inherit; }
.rf-tok { display: inline-flex; align-items: baseline; gap: 5px; padding: 1px 9px; margin: 0 1px; border-radius: 8px; border: 1px solid transparent; font-weight: 700; }
.rf-tok-tag { font-size: 11px; font-weight: 800; }
.rf-tok-per { background: #e9ecfb; color: #2f3f99; border-color: #c6cdf2; }
.rf-tok-org { background: #e5f6f0; color: #0b6b52; border-color: #b2e0d0; }
.rf-tok-loc { background: #f0e8fc; color: #4848ad; border-color: #d6c5f2; }
.rf-tok-num { background: #fff1d3; color: #7a4a00; border-color: #f5dca4; }
.rf-tok-attr { background: #fbeefa; color: #8a2fa8; border-bottom: 2px dashed #a957c9; border-radius: 6px 6px 0 0; }
.rf-tok-alert { background: #fde8ec; color: #a31d3a; border-color: #f6bfca; }
.rf-tok-more { color: var(--rf-muted); font-style: italic; font-size: 13px; }
.rf-spec { margin-bottom: 16px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 9px; }
.rf-spec > div { box-sizing: border-box; padding: 9px 13px; border-radius: 13px; background: #ffffff; border: 1px solid var(--rf-line); }
.rf-spec span { display: block; font-size: 12px; line-height: 1.4; font-weight: 600; color: var(--rf-muted); }
.rf-spec b { display: block; font-size: 13.2px; line-height: 1.5; font-weight: 800; color: var(--rf-ink); overflow-wrap: anywhere; }

/* Thẻ 4: quy trình & bảng ánh xạ */
.rf-pipe-intro { box-sizing: border-box; margin-bottom: 16px; padding: 16px 22px 18px; border-radius: 20px; background: linear-gradient(135deg, #efe7fb 0%, #fdf6fb 100%); border: 1px solid #ddcff2; }
.rf-pipe-intro > b { display: block; font-size: var(--rf-fs-title); line-height: 1.6; font-weight: 800; color: var(--rf-indigo); }
.rf-pipe-intro > div { margin: 4px 0 10px; font-size: 13px; line-height: 1.6; font-weight: 500; color: #3b4260; }
.rf-pipe-intro ul { display: flex; flex-wrap: wrap; gap: 6px; margin: 0; padding: 0; list-style: none; }
[data-testid="stMarkdownContainer"] .rf-pipe-intro li { display: inline-flex; align-items: center; min-height: 28px; margin: 0; padding: 0 12px; border-radius: 999px; background: #ffffff; border: 1px solid #cdbbea; color: var(--rf-indigo); font-size: 12px; font-weight: 700; }
.rf-map { margin-bottom: 16px; overflow-x: auto; border-radius: 18px; border: 1px solid var(--rf-line); background: #ffffff; box-shadow: var(--rf-shadow); }
[data-testid="stMarkdownContainer"] .rf-map table { width: 100%; min-width: 720px; margin: 0; border: 0; border-collapse: separate; border-spacing: 0; font-size: 13px; line-height: 1.58; text-align: left; }
[data-testid="stMarkdownContainer"] .rf-map :is(th, td) { padding: 13px 14px; border: 0; border-bottom: 1px solid #f0e8f9; vertical-align: top; color: var(--rf-muted); font-weight: 500; }
[data-testid="stMarkdownContainer"] .rf-map thead th { padding: 11px 14px; background: var(--rf-tint); border-bottom-color: #ddcff2; color: var(--rf-indigo); font-size: var(--rf-fs-small); font-weight: 800; }
[data-testid="stMarkdownContainer"] .rf-map td:nth-child(1) { width: 25%; font-weight: 800; color: var(--rf-indigo); }
[data-testid="stMarkdownContainer"] .rf-map td:nth-child(2) { width: 27%; font-weight: 700; color: var(--rf-ink-2); }
[data-testid="stMarkdownContainer"] .rf-map tbody tr:last-child td { border-bottom: 0; }

@media (max-width: 1180px) {
  .rf-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 720px) {
  .rf-ring { right: 112px; }
  [data-testid="stStatusWidget"] { right: 186px; }
  .rf-ring-txt { display: none; }
  [data-testid="stMarkdownContainer"] h2.rf-art-headline { font-size: 23px; }
  .rf-flow-box, .rf-claim-card { padding-inline: 15px; }
}
@media (prefers-reduced-motion: reduce) {
  .rf-spin, .rf-bunny-body, .rf-bunny-eyes, .rf-page-flip, .rf-paw-right { animation: none; }
  .stButton button, .st-key-rf_back button::before { transition: none; }
}
""".replace("__ARROW__", _ARROW_LEFT).replace("__BUNNY__", _BUNNY_STATUS_SVG)
)
