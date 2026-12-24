"""Giao diện Streamlit cho Readifine MVP."""

import pandas as pd
import streamlit as st

from readifine.config import get_settings
from readifine.cross_check import run_cross_check
from readifine.cross_check.gemini_client import MissingApiKeyError
from readifine.extractor import extract_from_text, extract_from_url
from readifine.logic_check import run_logic_check
from readifine.schemas import Article

VERDICT_LABELS = {
    "supported": "✅ Được xác nhận",
    "contradicted": "❌ Mâu thuẫn",
    "not_mentioned": "➖ Không đề cập",
}

st.set_page_config(page_title="Readifine", page_icon="🔎", layout="wide")

st.title("🔎 Readifine")
st.caption(
    "Kiểm tra **tín hiệu tin cậy nội tại** (Hugging Face + heuristics) "
    "và **đối chiếu nguồn bên ngoài** (Gemini + Google Search Grounding) "
    "cho tin tức tiếng Việt."
)

tab_url, tab_text = st.tabs(["Dán URL", "Dán nội dung"])

url_input = ""
text_title_input = ""
text_body_input = ""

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
        height=220,
        placeholder="Dán nội dung bài báo tiếng Việt tại đây...",
    )
    analyze_text = st.button("Phân tích nội dung", type="primary", key="btn_text")

article: Article | None = None
if analyze_url or analyze_text:
    try:
        with st.spinner("Đang đọc và trích xuất bài báo..."):
            if analyze_url:
                article = extract_from_url(url_input)
            else:
                article = extract_from_text(text_body_input, title=text_title_input or None)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Không thể đọc bài báo: {exc}")

if article is not None:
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

    # Luồng 1: Kiểm tra logic nội tại
    with col_left:
        st.header("Luồng 1 – Kiểm tra logic")
        try:
            with st.status("Đang phân tích các tín hiệu nội tại...", expanded=True) as status:
                st.write("Chạy heuristics, NER và NLI tiêu đề ↔ nội dung...")
                logic_report = run_logic_check(article)
                status.update(label="Hoàn tất kiểm tra logic", state="complete", expanded=False)

            if logic_report.credibility_score is not None:
                st.metric(
                    "Điểm tín hiệu tin cậy",
                    f"{logic_report.credibility_score * 100:.0f} / 100",
                    help=(
                        "Đây là điểm tổng hợp dấu hiệu trình bày (nhất quán tiêu đề, "
                        "dẫn nguồn, văn phong, số liệu) — KHÔNG phải xác suất thật/giả tuyệt đối."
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

    # Luồng 2: Đối chiếu nguồn qua Gemini + Google Search Grounding
    with col_right:
        st.header("Luồng 2 – Đối chiếu nguồn")
        if not get_settings().gemini_api_key:
            st.warning(
                "Chưa cấu hình `GEMINI_API_KEY`. Hãy chạy `cp .env.example .env`, "
                "điền API key từ [Google AI Studio](https://aistudio.google.com/apikey) "
                "rồi khởi động lại ứng dụng để bật Luồng 2."
            )
        else:
            try:
                with st.status("Đang đối chiếu với nguồn bên ngoài...", expanded=True) as status:
                    cross_report = run_cross_check(article, on_step=status.write)
                    status.update(
                        label="Hoàn tất đối chiếu nguồn",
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

                st.subheader("Kết quả từng nhận định")
                if cross_report.verdicts:
                    verdict_rows = [
                        {
                            "Nhận định": v.claim,
                            "Đánh giá": VERDICT_LABELS.get(v.verdict, v.verdict),
                            "Bằng chứng": v.evidence,
                            "Nguồn": ", ".join(v.source_urls),
                        }
                        for v in cross_report.verdicts
                    ]
                    st.dataframe(
                        pd.DataFrame(verdict_rows),
                        use_container_width=True,
                        hide_index=True,
                    )
                else:
                    st.caption("Chưa có nhận định nào để hiển thị.")
            except MissingApiKeyError as exc:
                st.warning(str(exc))
            except Exception as exc:  # noqa: BLE001
                st.error(f"Luồng 2 gặp lỗi: {exc}")
