"""Giao diện Streamlit cho Readifine (Landing Page Liquid Glass + Không gian phân tích)."""

import hashlib
import re

import pandas as pd
import streamlit as st

from readifine.config import get_settings
from readifine.cross_check import (
    has_hf_verifier,
    run_cross_check_with_context,
    verify_claims_with_hf_sources,
)
from readifine.cross_check.cache import (
    article_cache_key,
    load_cached,
    load_history,
    normalize_url,
    record_history,
    save_cached,
)
from readifine.cross_check.gemini_client import MissingApiKeyError
from readifine.demo_presets import DEMO_PRESETS, DemoPreset
from readifine.extractor import extract_from_text, extract_from_url
from readifine.landing import build_streamlit_landing_html
from readifine.logic_check import run_logic_check
from readifine.schemas import Article, Claim, ClaimVerdict, CrossCheckReport, LogicReport

VERDICT_LABELS = {
    "supported": "✅ Được xác nhận",
    "contradicted": "❌ Mâu thuẫn",
    "not_mentioned": "➖ Không đề cập",
}

WORKSPACE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {
  font-family: 'Manrope', -apple-system, BlinkMacSystemFont, sans-serif;
}
[data-testid="stAppViewContainer"] {
  background: linear-gradient(180deg, #edf4ff 0%, #f8fbff 220px, #ffffff 480px);
}
</style>
"""


def _fallback_claims_from_article(article: Article, max_claims: int = 5) -> list[Claim]:
    """Rút nhanh các câu có số liệu/thực thể từ bài báo khi chạy offline không có Gemini."""
    sentences = [
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+|\n+", article.text)
        if 35 <= len(s.strip()) <= 320
    ]
    ranked = sorted(sentences, key=lambda s: bool(re.search(r"\d", s)), reverse=True)
    chosen = ranked[:max_claims] or [article.title]
    return [Claim(text=c) for c in chosen]


def _render_verdicts_table(verdicts: list[ClaimVerdict]) -> None:
    if not verdicts:
        st.caption("Chưa có nhận định nào để hiển thị.")
        return
    rows = [
        {
            "Nhận định": v.claim,
            "Đánh giá": VERDICT_LABELS.get(v.verdict, v.verdict),
            "Bằng chứng": v.evidence,
            "Nguồn": ", ".join(v.source_urls),
        }
        for v in verdicts
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


st.set_page_config(page_title="Readifine", page_icon="🔎", layout="wide")

mode = st.query_params.get("mode", "landing")
if mode != "app":
    st.markdown(build_streamlit_landing_html(cta_href="?mode=app"), unsafe_allow_html=True)
    st.stop()

st.markdown(WORKSPACE_CSS, unsafe_allow_html=True)

settings = get_settings()
hf_available = has_hf_verifier()

with st.sidebar:
    if st.button("← Trang giới thiệu", use_container_width=True):
        st.query_params["mode"] = "landing"
        st.rerun()

    st.header("⚙️ Cấu hình & Cache")
    if settings.gemini_api_key:
        st.success(f"Gemini: `{settings.gemini_model}` (đã có key)")
    else:
        st.warning("Gemini: chưa cấu hình `GEMINI_API_KEY`")
    st.caption(f"**NLI model:** `{settings.nli_model}`")
    st.caption(f"**NER model:** `{settings.ner_model}`")
    if settings.reintel_model:
        st.caption(f"**ReINTEL model:** `{settings.reintel_model}`")
    else:
        st.caption("**ReINTEL model:** *(chưa bật — đặt `REINTEL_MODEL` trong `.env`)*")

    bypass_cache = st.checkbox("Bỏ qua cache (chạy mới)", value=False)
    enable_hf_verifier = st.checkbox(
        "Chạy đối chiếu mã nguồn mở (bge-m3 + Reranker + NLI)",
        value=hf_available,
        disabled=not hf_available,
        help=(
            "So sánh trực tiếp kết quả Gemini với pipeline mã nguồn mở trên Hugging Face."
            if hf_available
            else "Yêu cầu module `hf_verifier.py`."
        ),
    )

    st.divider()
    st.subheader("🕘 Lịch sử phân tích gần đây")
    history_items = load_history()
    selected_history_article: Article | None = None
    if not history_items:
        st.caption("Chưa có bài báo nào trong lịch sử.")
    else:
        for idx, item in enumerate(history_items[:8]):
            score = item.get("credibility_score")
            score_txt = f"{score * 100:.0f}/100" if isinstance(score, int | float) else "N/A"
            label = f"{item.get('title', 'Bài báo')[:55]} ({score_txt})"
            if st.button(label, key=f"hist_{idx}", use_container_width=True):
                selected_history_article = Article.model_validate(item["article"])

st.title("🔎 Readifine")
st.caption(
    "Kiểm tra **tín hiệu tin cậy nội tại** (Hugging Face + heuristics) "
    "và **đối chiếu nguồn bên ngoài** (Gemini Search Grounding + Open-Source HF Verifier) "
    "cho tin tức tiếng Việt."
)

selected_preset: DemoPreset | None = None
with st.container():
    st.caption("🧪 **Thử nhanh kịch bản Demo (1-Click — hoạt động cả khi mạng yếu):**")
    preset_cols = st.columns(len(DEMO_PRESETS))
    for col, preset in zip(preset_cols, DEMO_PRESETS, strict=True):
        with col:
            if st.button(
                preset.button_label,
                key=f"preset_{preset.key}",
                help=preset.badge,
                use_container_width=True,
            ):
                selected_preset = preset

tab_url, tab_text = st.tabs(["Dán URL", "Dán nội dung"])

with tab_url:
    url_input = st.text_input(
        "Đường dẫn bài báo (VnExpress, Thanh Niên, Tuổi Trẻ...)",
        placeholder="https://vnexpress.net/...",
    )
    analyze_url = st.button("Phân tích URL", type="primary", key="btn_url")

with tab_text:
    text_title_input = st.text_input(
        "Tiêu đề (không bắt buộc — nếu bỏ trống sẽ lấy dòng đầu tiên)",
        placeholder="Nhập tiêu đề bài báo...",
    )
    text_body_input = st.text_area(
        "Nội dung bài báo",
        height=200,
        placeholder="Dán nội dung bài báo tiếng Việt tại đây...",
    )
    reference_text_input = ""
    if hf_available:
        reference_text_input = st.text_area(
            "Văn bản nguồn đối chiếu thủ công (tuỳ chọn — dùng cho HF Verifier offline)",
            height=120,
            placeholder="Dán nội dung 1–2 bài báo đối chiếu nếu muốn kiểm chứng offline...",
        )
    analyze_text = st.button("Phân tích nội dung", type="primary", key="btn_text")

article: Article | None = selected_history_article
if selected_preset is not None:
    article = selected_preset.article
    if not reference_text_input.strip() and selected_preset.reference_text:
        reference_text_input = selected_preset.reference_text

if analyze_url or analyze_text:
    try:
        with st.spinner("Đang đọc và trích xuất bài báo..."):
            if analyze_url:
                url_key = normalize_url(url_input)
                hashlib_key = article_cache_key(Article(url=url_key, title="_", text="_"))
                cached_art = (
                    None
                    if bypass_cache
                    else load_cached("articles", hashlib_key, Article)
                )
                if cached_art is not None:
                    article = cached_art
                else:
                    article = extract_from_url(url_input)
                    save_cached("articles", hashlib_key, article)
            else:
                article = extract_from_text(text_body_input, title=text_title_input or None)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Không thể đọc bài báo: {exc}")

if article is not None:
    art_key = article_cache_key(article)
    ref_hash = hashlib.sha256(reference_text_input.strip().encode("utf-8")).hexdigest()[:12]
    logic_sig = f"logic:{settings.nli_model}|{settings.ner_model}|{settings.reintel_model}"
    cross_sig = f"cross:{settings.gemini_model}|ref:{ref_hash}"

    st.divider()
    st.subheader(article.title)
    meta_parts = []
    if article.source:
        meta_parts.append(f"**Nguồn:** {article.source}")
    if article.published:
        meta_parts.append(f"**Ngày đăng:** {article.published}")
    meta_parts.append(f"**Độ dài:** {len(article.text.split())} từ")
    st.markdown(" · ".join(meta_parts))
    if article.url:
        st.markdown(f"[Mở bài gốc]({article.url})")

    with st.expander("Xem nội dung đã trích xuất"):
        st.write(article.text)

    col_left, col_right = st.columns(2, gap="large")
    logic_report: LogicReport | None = None
    cross_report: CrossCheckReport | None = None

    # Luồng 1: Kiểm tra logic nội tại
    with col_left:
        st.header("Luồng 1 – Kiểm tra logic")
        try:
            logic_report = (
                None
                if bypass_cache
                else load_cached("logic", art_key, LogicReport, signature=logic_sig)
            )
            if logic_report is not None:
                st.caption("⚡ Đọc kết quả Luồng 1 từ cache.")
            else:
                with st.status("Đang phân tích các tín hiệu nội tại...", expanded=True) as status:
                    st.write("Chạy heuristics, NER và NLI tiêu đề ↔ nội dung...")
                    logic_report = run_logic_check(article)
                    save_cached("logic", art_key, logic_report, signature=logic_sig)
                    status.update(
                        label="Hoàn tất kiểm tra logic", state="complete", expanded=False
                    )

            if logic_report.credibility_score is not None:
                st.metric(
                    "Điểm tín hiệu tin cậy",
                    f"{logic_report.credibility_score * 100:.0f} / 100",
                    help=(
                        "Điểm tổng hợp dấu hiệu trình bày (nhất quán tiêu đề, dẫn nguồn, "
                        "văn phong, số liệu) — KHÔNG phải xác suất thật/giả tuyệt đối."
                    ),
                )
            else:
                st.metric("Điểm tín hiệu tin cậy", "N/A")

            st.info(logic_report.summary)

            rows = [
                {
                    "Tiêu chí": s.name,
                    "Điểm": f"{s.score:.2f}" if s.score is not None else "Lỗi",
                    "Giải thích": s.explanation,
                }
                for s in logic_report.signals
            ]
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Luồng 1 gặp lỗi: {exc}")

    # Luồng 2: Đối chiếu nguồn qua Gemini + Open-Source HF Verifier
    with col_right:
        st.header("Luồng 2 – Đối chiếu nguồn")
        claims_for_hf: list[Claim] = []
        grounded_ctx_for_hf = ""

        if not settings.gemini_api_key:
            st.warning(
                "Chưa cấu hình `GEMINI_API_KEY`. Hãy chạy `cp .env.example .env`, "
                "điền API key từ [Google AI Studio](https://aistudio.google.com/apikey) "
                "rồi khởi động lại ứng dụng để bật tìm kiếm tự động qua Gemini."
            )
            if enable_hf_verifier and hf_available:
                try:
                    from readifine.cross_check.search import search_news_rss_fallback

                    claims_for_hf = _fallback_claims_from_article(article)
                    with st.status(
                        "Đang tìm nguồn RSS & chạy HF Verifier...", expanded=True
                    ) as status:
                        rss_sources, rss_ctx = (
                            ([], "")
                            if reference_text_input.strip()
                            else search_news_rss_fallback(article, k=5)
                        )
                        hf_verdicts = verify_claims_with_hf_sources(
                            claims=claims_for_hf,
                            sources=rss_sources,
                            grounded_context=rss_ctx,
                            reference_text=reference_text_input,
                            on_step=status.write,
                        )
                        status.update(
                            label="Hoàn tất đối chiếu bằng HF Verifier",
                            state="complete",
                            expanded=False,
                        )
                    if rss_sources:
                        st.subheader(f"Nguồn liên quan qua RSS ({len(rss_sources)})")
                        for idx, src in enumerate(rss_sources, start=1):
                            st.markdown(f"{idx}. [{src.title}]({src.url})")
                    st.subheader("Kết quả đối chiếu (Open-Source HF Verifier)")
                    _render_verdicts_table(hf_verdicts)
                except Exception as exc:  # noqa: BLE001
                    st.error(f"HF Verifier gặp lỗi: {exc}")
        else:
            try:
                cross_report = (
                    None
                    if bypass_cache
                    else load_cached("cross", art_key, CrossCheckReport, signature=cross_sig)
                )
                if cross_report is not None:
                    st.caption("⚡ Đọc kết quả Gemini từ cache.")
                    claims_for_hf = [Claim(text=v.claim) for v in cross_report.verdicts]
                else:
                    with st.status(
                        "Đang đối chiếu với nguồn bên ngoài (Gemini)...", expanded=True
                    ) as status:
                        cross_report, claims_for_hf, grounded_ctx_for_hf = (
                            run_cross_check_with_context(
                                article,
                                on_step=status.write,
                                extra_context=reference_text_input,
                            )
                        )
                        save_cached("cross", art_key, cross_report, signature=cross_sig)
                        status.update(
                            label="Hoàn tất đối chiếu nguồn (Gemini)",
                            state="complete",
                            expanded=False,
                        )

                st.info(cross_report.overall_summary)

                st.subheader(f"Nguồn liên quan ({len(cross_report.sources)})")
                if cross_report.sources:
                    for idx, src in enumerate(cross_report.sources, start=1):
                        st.markdown(f"{idx}. [{src.title}]({src.url})")
                else:
                    st.caption("Không tìm thấy đường dẫn nguồn cụ thể từ grounding.")

                hf_verdicts: list[ClaimVerdict] | None = None
                if enable_hf_verifier and hf_available and claims_for_hf:
                    claims_digest = hashlib.sha256(
                        "\n".join(c.text for c in claims_for_hf).encode("utf-8")
                    ).hexdigest()[:12]
                    hf_sig = f"hf:{settings.nli_model}|ref:{ref_hash}|claims:{claims_digest}"
                    hf_verdicts = (
                        None
                        if bypass_cache
                        else load_cached(
                            "hf_verdicts", art_key, list[ClaimVerdict], signature=hf_sig
                        )
                    )
                    if hf_verdicts is None:
                        with st.status(
                            "Đang đối chiếu song song bằng HF Verifier...", expanded=True
                        ) as hf_status:
                            hf_verdicts = verify_claims_with_hf_sources(
                                claims=claims_for_hf,
                                sources=cross_report.sources,
                                grounded_context=grounded_ctx_for_hf,
                                reference_text=reference_text_input,
                                on_step=hf_status.write,
                            )
                            save_cached("hf_verdicts", art_key, hf_verdicts, signature=hf_sig)
                            hf_status.update(
                                label="Hoàn tất đối chiếu bằng HF Verifier",
                                state="complete",
                                expanded=False,
                            )

                st.subheader("Kết quả từng nhận định")
                if hf_verdicts is not None:
                    hf_by_claim = {h.claim.strip(): h.verdict for h in hf_verdicts}
                    paired = [
                        (g.verdict, hf_by_claim[g.claim.strip()])
                        for g in cross_report.verdicts
                        if g.claim.strip() in hf_by_claim
                    ]
                    if paired:
                        agree = sum(1 for gv, hv in paired if gv == hv)
                        st.caption(
                            f"Độ đồng thuận Gemini ↔ Open-Source HF Verifier: "
                            f"**{agree}/{len(paired)}** nhận định."
                        )
                    t_gem, t_hf = st.tabs(
                        ["Gemini Grounding", "Open-Source HF (bge-m3 + Reranker + NLI)"]
                    )
                    with t_gem:
                        _render_verdicts_table(cross_report.verdicts)
                    with t_hf:
                        _render_verdicts_table(hf_verdicts)
                else:
                    _render_verdicts_table(cross_report.verdicts)
            except MissingApiKeyError as exc:
                st.warning(str(exc))
            except Exception as exc:  # noqa: BLE001
                st.error(f"Luồng 2 gặp lỗi: {exc}")

    record_history(
        article,
        credibility_score=logic_report.credibility_score if logic_report else None,
        verdicts_count=len(cross_report.verdicts) if cross_report else 0,
    )
