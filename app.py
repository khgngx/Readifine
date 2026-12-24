"""Giao diện Streamlit cho Readifine (Landing Page Liquid Glass + Scientific NLP Workbench)."""

import hashlib
import re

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
from readifine.logic_check.diagnostics import ArticleDiagnostics, compute_article_diagnostics
from readifine.logic_check.text_representation import analyze_text_representation
from readifine.schemas import Article, Claim, ClaimVerdict, CrossCheckReport, LogicReport
from readifine.ui_views import (
    render_article_and_kpi_strip,
    render_course_representation_tab,
    render_cross_check_charts,
    render_gauge_and_signals,
    render_paragraph_nli_chart,
    render_radar_svg,
    render_semantic_anatomy_tab,
    render_verdict_cards,
    render_weighted_contribution_chart,
    render_workbench_header,
)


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


st.set_page_config(page_title="Readifine", page_icon="readifine/assets/app_icon.png", layout="wide")

mode = st.query_params.get("mode", "landing")
if mode != "app":
    st.markdown(build_streamlit_landing_html(cta_href="?mode=app"), unsafe_allow_html=True)
    st.stop()

incoming_url = str(st.query_params.get("url", "")).strip()
if incoming_url and st.session_state.get("last_qp_url") != incoming_url:
    st.session_state["last_qp_url"] = incoming_url
    try:
        with st.spinner("Đang đọc bài báo..."):
            st.session_state["active_article"] = extract_from_url(incoming_url)
    except Exception as exc:  # noqa: BLE001
        st.session_state["qp_error"] = f"Không đọc được URL: {exc}"
    st.query_params.pop("url", None)

settings = get_settings()
hf_available = has_hf_verifier()

if st.session_state.get("qp_error"):
    st.error(st.session_state.pop("qp_error"))

render_workbench_header(
    nli_model=settings.nli_model,
    ner_model=settings.ner_model,
    gemini_model=settings.gemini_model,
    has_key=bool(settings.gemini_api_key),
)

with st.sidebar:
    if st.button("← Trang giới thiệu", use_container_width=True):
        st.query_params["mode"] = "landing"
        st.rerun()

    st.header("⚙️ Cấu hình & Pipeline")
    if settings.gemini_api_key:
        st.success(f"Gemini: `{settings.gemini_model}` (đã kết nối)")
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
        value=False,
        disabled=not hf_available,
        help=(
            "So sánh trực tiếp kết quả Gemini với pipeline mã nguồn mở trên Hugging Face "
            "(lần đầu bật sẽ tải ~4.5 GB trọng số bge-m3 & reranker về cache máy)."
            if hf_available
            else "Yêu cầu module `hf_verifier.py`."
        ),
    )

    st.divider()
    st.subheader("🕘 Lịch sử phân tích gần đây")
    history_items = load_history()
    if not history_items:
        st.caption("Chưa có bài báo nào trong lịch sử.")
    else:
        for idx, item in enumerate(history_items[:8]):
            score = item.get("credibility_score")
            score_txt = f"{score * 100:.0f}/100" if isinstance(score, int | float) else "N/A"
            label = f"{item.get('title', 'Bài báo')[:52]} ({score_txt})"
            if st.button(label, key=f"hist_{idx}", use_container_width=True):
                st.session_state["active_article"] = Article.model_validate(item["article"])
                st.session_state["active_ref_text"] = ""

selected_preset: DemoPreset | None = None
with st.container():
    st.caption("🧪 **Chọn nhanh kịch bản Demo 1-Click (minh họa 3 nhóm bài báo điển hình):**")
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

is_initial_input = "active_article" not in st.session_state and selected_preset is None
with st.expander(
    "📥 Nhập bài báo mới (Dán URL báo chí hoặc Dán văn bản)", expanded=is_initial_input
):
    tab_url, tab_text = st.tabs(["🔗 Dán URL bài báo", "📝 Dán nội dung văn bản"])

    with tab_url:
        url_input = st.text_input(
            "Đường dẫn bài báo (VnExpress, Thanh Niên, Tuổi Trẻ, Dân Trí...)",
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
            height=180,
            placeholder="Dán nội dung bài báo tiếng Việt tại đây...",
        )
        manual_ref_input = ""
        if hf_available:
            manual_ref_input = st.text_area(
                "Văn bản nguồn đối chiếu bổ sung (tuỳ chọn — dùng cho cả Gemini & HF Verifier)",
                height=105,
                placeholder="Dán nội dung 1–2 bài báo đối chiếu nếu muốn kiểm chứng offline...",
            )
        analyze_text = st.button("Phân tích nội dung", type="primary", key="btn_text")

if selected_preset is not None:
    st.session_state["active_article"] = selected_preset.article
    st.session_state["active_ref_text"] = selected_preset.reference_text

if analyze_url or analyze_text:
    try:
        with st.spinner("Đang đọc và trích xuất bài báo..."):
            if analyze_url:
                url_key = normalize_url(url_input)
                hashlib_key = article_cache_key(Article(url=url_key, title="_", text="_"))
                cached_art = (
                    None if bypass_cache else load_cached("articles", hashlib_key, Article)
                )
                if cached_art is not None:
                    loaded_art = cached_art
                else:
                    loaded_art = extract_from_url(url_input)
                    save_cached("articles", hashlib_key, loaded_art)
                st.session_state["active_article"] = loaded_art
                st.session_state["active_ref_text"] = ""
            else:
                loaded_art = extract_from_text(text_body_input, title=text_title_input or None)
                st.session_state["active_article"] = loaded_art
                st.session_state["active_ref_text"] = manual_ref_input
    except Exception as exc:  # noqa: BLE001
        st.error(f"Không thể đọc bài báo: {exc}")

article: Article | None = st.session_state.get("active_article")
reference_text_input: str = st.session_state.get("active_ref_text", "")

if article is not None:
    art_key = article_cache_key(article)
    ref_hash = hashlib.sha256(reference_text_input.strip().encode("utf-8")).hexdigest()[:12]
    logic_sig = f"logic:{settings.nli_model}|{settings.ner_model}|{settings.reintel_model}"
    diag_sig = f"diag:v1:{settings.nli_model}|{settings.ner_model}"
    cross_sig = f"cross:{settings.gemini_model}|ref:{ref_hash}"

    logic_report: LogicReport | None = None
    diagnostics: ArticleDiagnostics | None = None
    cross_report: CrossCheckReport | None = None
    hf_verdicts: list[ClaimVerdict] | None = None
    cross_error_msg: str | None = None
    logic_from_cache = False
    cross_from_cache = False

    # 1. Chạy Luồng 1 + Chẩn đoán ngữ nghĩa chuyên sâu (cùng dùng model NLI & NER local đã nạp)
    try:
        logic_report = (
            None
            if bypass_cache
            else load_cached("logic", art_key, LogicReport, signature=logic_sig)
        )
        diagnostics = (
            None
            if bypass_cache
            else load_cached("diagnostics", art_key, ArticleDiagnostics, signature=diag_sig)
        )
        if logic_report is not None and diagnostics is not None:
            logic_from_cache = True
        else:
            with st.spinner("Đang phân tích tín hiệu ngữ nghĩa, NLI từng đoạn & thực thể NER..."):
                if logic_report is None:
                    logic_report = run_logic_check(article)
                    save_cached("logic", art_key, logic_report, signature=logic_sig)
                if diagnostics is None:
                    diagnostics = compute_article_diagnostics(article)
                    save_cached("diagnostics", art_key, diagnostics, signature=diag_sig)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Luồng 1 gặp lỗi: {exc}")

    # 2. Chạy Luồng 2 (Gemini + Search/RSS và/hoặc Open-Source HF Verifier)
    claims_for_hf: list[Claim] = []
    grounded_ctx_for_hf = ""
    if settings.gemini_api_key:
        try:
            cross_report = (
                None
                if bypass_cache
                else load_cached("cross", art_key, CrossCheckReport, signature=cross_sig)
            )
            if cross_report is not None:
                cross_from_cache = True
                claims_for_hf = [Claim(text=v.claim) for v in cross_report.verdicts]
            else:
                with st.status(
                    "Đang đối chiếu chéo với các nguồn báo bên ngoài...", expanded=True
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
                        label="Hoàn tất đối chiếu đa nguồn",
                        state="complete",
                        expanded=False,
                    )

            if enable_hf_verifier and hf_available and claims_for_hf:
                claims_digest = hashlib.sha256(
                    "\n".join(c.text for c in claims_for_hf).encode("utf-8")
                ).hexdigest()[:12]
                hf_sig = f"hf:{settings.nli_model}|ref:{ref_hash}|claims:{claims_digest}"
                hf_verdicts = (
                    None
                    if bypass_cache
                    else load_cached("hf_verdicts", art_key, list[ClaimVerdict], signature=hf_sig)
                )
                if hf_verdicts is None:
                    with st.status(
                        "Đang chạy kiểm chứng độc lập bằng HF Verifier...", expanded=True
                    ) as hf_status:
                        hf_verdicts = verify_claims_with_hf_sources(
                            claims=claims_for_hf,
                            sources=cross_report.sources if cross_report else [],
                            grounded_context=grounded_ctx_for_hf,
                            reference_text=reference_text_input,
                            on_step=hf_status.write,
                        )
                        save_cached("hf_verdicts", art_key, hf_verdicts, signature=hf_sig)
                        hf_status.update(
                            label="Hoàn tất HF Verifier",
                            state="complete",
                            expanded=False,
                        )
        except MissingApiKeyError as exc:
            cross_error_msg = str(exc)
        except Exception as exc:  # noqa: BLE001
            cross_error_msg = f"Luồng 2 gặp lỗi: {exc}"
    elif enable_hf_verifier and hf_available:
        try:
            from readifine.cross_check.search import search_news_rss_fallback

            claims_for_hf = _fallback_claims_from_article(article)
            with st.status("Đang tìm nguồn RSS & chạy HF Verifier...", expanded=True) as status:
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
                cross_report = CrossCheckReport(
                    verdicts=hf_verdicts,
                    sources=rss_sources,
                    overall_summary=(
                        "Kết quả đối chiếu trực tiếp từ pipeline mã nguồn mở "
                        "(bge-m3 + Reranker + NLI)."
                    ),
                )
                status.update(
                    label="Hoàn tất đối chiếu bằng HF Verifier",
                    state="complete",
                    expanded=False,
                )
        except Exception as exc:  # noqa: BLE001
            cross_error_msg = f"HF Verifier gặp lỗi: {exc}"

    # 3. Hiển thị dải tiêu đề bài báo + 4 chỉ số KPI tổng quát
    if diagnostics is not None:
        render_article_and_kpi_strip(article, logic_report, cross_report, diagnostics)

    # 4. Bốn chế độ xem trực quan rõ ràng (Bấm chuyển tab tức thì)
    view_overview, view_charts, view_semantic, view_course = st.tabs(
        [
            "⚖️ 1. Kết quả Đối chiếu 2 Luồng",
            "📊 2. Biểu đồ Độ uy tín & NLI",
            "🧬 3. Giải phẫu Ngữ nghĩa & NER",
            "🎓 4. Biểu diễn Văn bản (BoW · TF-IDF · VSM · t-SNE)",
        ]
    )

    with view_overview:
        col_left, col_right = st.columns([1, 1.15], gap="large")

        with col_left:
            if logic_from_cache:
                st.caption("⚡ Tín hiệu Luồng 1 đọc nhanh từ cache.")
            if logic_report is not None:
                render_gauge_and_signals(logic_report)

        with col_right:
            flow2_head = (
                '<div class="rf-flow-head">'
                '<span class="rf-flow-tag" style="background:#ecfdf5;color:#047857;">'
                "🌐 LUỒNG 2 · ĐỐI CHIẾU CHÉO ĐA NGUỒN</span>"
                "<span style=\"font-family:'JetBrains Mono',monospace;"
                'font-size:11px;color:#64748b;">Search / RSS + Verifier</span></div>'
            )
            st.markdown(flow2_head, unsafe_allow_html=True)
            if cross_from_cache:
                st.caption("⚡ Kết quả đối chiếu đọc nhanh từ cache.")
            if cross_error_msg:
                st.error(cross_error_msg)
            elif cross_report is None:
                st.warning(
                    "Chưa cấu hình `GEMINI_API_KEY`. Hãy điền key vào `.env` hoặc bật "
                    "**Chạy đối chiếu mã nguồn mở** ở thanh bên trái để kiểm chứng chéo."
                )
            else:
                st.info(cross_report.overall_summary)
                if cross_report.sources:
                    with st.expander(
                        f"📰 Danh sách {len(cross_report.sources)} nguồn báo liên quan đã thu thập",
                        expanded=True,
                    ):
                        for idx, src in enumerate(cross_report.sources, start=1):
                            st.markdown(f"{idx}. [{src.title}]({src.url})")

                if hf_verdicts is not None and settings.gemini_api_key:
                    hf_by_claim = {h.claim.strip(): h.verdict for h in hf_verdicts}
                    paired = [
                        (g.verdict, hf_by_claim[g.claim.strip()])
                        for g in cross_report.verdicts
                        if g.claim.strip() in hf_by_claim
                    ]
                    if paired:
                        agree = sum(1 for gv, hv in paired if gv == hv)
                        st.caption(
                            f"🤝 Độ đồng thuận **Gemini ↔ Open-Source HF Verifier**: "
                            f"**{agree}/{len(paired)}** nhận định."
                        )
                    t_gem, t_hf = st.tabs(
                        ["✦ Phán định Gemini", "🤗 Open-Source HF (bge-m3 + Reranker + NLI)"]
                    )
                    with t_gem:
                        render_verdict_cards(cross_report.verdicts)
                    with t_hf:
                        render_verdict_cards(hf_verdicts)
                else:
                    render_verdict_cards(cross_report.verdicts)

    with view_charts:
        if logic_report is not None:
            r_col1, r_col2 = st.columns([1, 1.25], gap="large")
            with r_col1:
                render_radar_svg(logic_report.signals)
            with r_col2:
                render_weighted_contribution_chart(logic_report.signals)

        st.divider()
        if diagnostics is not None:
            render_paragraph_nli_chart(diagnostics)

        st.divider()
        render_cross_check_charts(cross_report)

    with view_semantic:
        if diagnostics is not None:
            render_semantic_anatomy_tab(
                diagnostics=diagnostics,
                nli_model=settings.nli_model,
                ner_model=settings.ner_model,
                reintel_model=settings.reintel_model,
            )
        with st.expander("📄 Xem toàn văn thô đã trích xuất"):
            st.write(article.text)

    with view_course:
        rep_course = analyze_text_representation(
            article=article,
            diagnostics=diagnostics,
            cross_report=cross_report,
        )
        render_course_representation_tab(rep_course)

    record_history(
        article,
        credibility_score=logic_report.credibility_score if logic_report else None,
        verdicts_count=len(cross_report.verdicts) if cross_report else 0,
    )
