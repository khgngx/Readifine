"""Tìm kiếm bài báo liên quan bằng Gemini Google Search Grounding."""

from google.genai import types

from readifine.config import get_settings
from readifine.cross_check.gemini_client import get_client
from readifine.schemas import Article, SourceArticle


def find_related_sources(article: Article, k: int = 5) -> tuple[list[SourceArticle], str]:
    """Tìm tối đa k bài báo liên quan và trả kèm văn bản tổng hợp có grounding.

    Lưu ý: Không kết hợp tool google_search với response_schema trong cùng một request,
    nên bước này chỉ trả text + grounding_chunks; bước phân tích JSON tách riêng ở verifier.py.
    """
    client = get_client()
    model = get_settings().gemini_model

    exclude_note = (
        f"Không lấy lại đúng bài gốc tại URL: {article.url}\n" if article.url else ""
    )
    prompt = (
        f"Hãy tìm {k} bài báo liên quan và mới nhất về cùng sự kiện dưới đây, ưu tiên các "
        f"nguồn báo chí uy tín tiếng Việt (VnExpress, Tuổi Trẻ, Thanh Niên, VTV, VietnamPlus, "
        f"Cổng thông tin Chính phủ, BBC/Reuters nếu là tin quốc tế).\n"
        f"{exclude_note}"
        f"Tóm tắt ngắn gọn các thông tin chính từ từng nguồn tìm được (tên nguồn, mốc thời gian, "
        f"số liệu, diễn biến) để phục vụ việc kiểm chứng chéo.\n\n"
        f"Tiêu đề bài cần kiểm: {article.title}\n"
        f"Trích đoạn:\n{article.text[:1500]}"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())],
            temperature=0.2,
        ),
    )

    sources: list[SourceArticle] = []
    seen_urls: set[str] = set()
    candidates = getattr(response, "candidates", None) or []
    if candidates:
        grounding = getattr(candidates[0], "grounding_metadata", None)
        chunks = getattr(grounding, "grounding_chunks", None) or []
        for chunk in chunks:
            web = getattr(chunk, "web", None)
            if not web:
                continue
            url = (getattr(web, "uri", None) or "").strip()
            title = (getattr(web, "title", None) or "").strip() or url
            if not url or url in seen_urls or (article.url and url == article.url):
                continue
            seen_urls.add(url)
            sources.append(SourceArticle(title=title, url=url, snippet=None))
            if len(sources) >= k:
                break

    grounded_context = (response.text or "").strip()
    return sources, grounded_context
