"""Tìm kiếm bài báo liên quan bằng Gemini Google Search Grounding và tách đoạn văn nguồn."""

from __future__ import annotations

import re

import trafilatura
from google.genai import types

from readifine.config import get_settings
from readifine.cross_check.cache import normalize_url
from readifine.cross_check.gemini_client import get_client
from readifine.schemas import Article, SourceArticle

_REDIRECT_HOSTS = ("vertexaisearch.cloud.google.com",)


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
    date_note = f"Thời điểm bài gốc: {article.published}\n" if article.published else ""
    prompt = (
        f"Hãy dùng Google Search tìm {k} bài báo liên quan trực tiếp đến sự kiện dưới đây, "
        f"ưu tiên các cơ quan báo chí chính thống tiếng Việt (VnExpress, Tuổi Trẻ, Thanh Niên, "
        f"VTV, VietnamPlus, Dân Trí, Lao Động, Báo Chính phủ; hoặc Reuters/BBC/AP quốc tế).\n"
        f"{exclude_note}{date_note}"
        f"Yêu cầu trình bày kết quả tìm kiếm:\n"
        f"- Tách thành từng đoạn ngắn theo từng nguồn báo tìm được.\n"
        f"- Giữ nguyên các con số, mốc ngày giờ, tên người, tên cơ quan, địa điểm được nguồn nêu.\n"
        f"- Nếu không tìm thấy nguồn đáng tin nào nói về sự kiện này, hãy ghi rõ "
        f"'KHÔNG TÌM THẤY NGUỒN LIÊN QUAN' và không suy đoán thêm.\n\n"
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

    orig_norm = normalize_url(article.url) if article.url else None
    sources: list[SourceArticle] = []
    seen_urls: set[str] = set()
    chunk_snippets: dict[int, list[str]] = {}

    candidates = getattr(response, "candidates", None) or []
    if candidates:
        grounding = getattr(candidates[0], "grounding_metadata", None)
        supports = getattr(grounding, "grounding_supports", None) or []
        for sup in supports:
            seg = getattr(sup, "segment", None)
            seg_text = (getattr(seg, "text", None) or "").strip()
            idxs = getattr(sup, "grounding_chunk_indices", None) or []
            if seg_text:
                for idx in idxs:
                    chunk_snippets.setdefault(int(idx), []).append(seg_text)

        chunks = getattr(grounding, "grounding_chunks", None) or []
        for idx, chunk in enumerate(chunks):
            web = getattr(chunk, "web", None)
            if not web:
                continue
            url = (getattr(web, "uri", None) or "").strip()
            title = (getattr(web, "title", None) or "").strip() or url
            if not url:
                continue
            norm = normalize_url(url)
            if norm in seen_urls or (orig_norm and norm == orig_norm):
                continue
            seen_urls.add(norm)
            snippets = chunk_snippets.get(idx, [])
            snippet = " ".join(dict.fromkeys(snippets))[:320] if snippets else None
            sources.append(SourceArticle(title=title, url=url, snippet=snippet))
            if len(sources) >= k:
                break

    grounded_context = (response.text or "").strip()
    return sources, grounded_context


def _split_into_passages(text: str, max_chars: int = 550, min_chars: int = 45) -> list[str]:
    """Tách văn bản dài thành các đoạn 2–4 câu vừa với giới hạn 512 token của NLI/Reranker."""
    raw_blocks = [re.sub(r"\s+", " ", blk).strip() for blk in re.split(r"\n+", text)]
    passages: list[str] = []
    for blk in raw_blocks:
        blk = blk.lstrip("-*• ").strip()
        if len(blk) < min_chars:
            continue
        if len(blk) <= max_chars:
            passages.append(blk)
            continue
        sentences = re.split(r"(?<=[.!?])\s+", blk)
        buf = ""
        for sent in sentences:
            if not sent:
                continue
            candidate = f"{buf} {sent}".strip() if buf else sent
            if len(candidate) <= max_chars:
                buf = candidate
            else:
                if len(buf) >= min_chars:
                    passages.append(buf)
                buf = sent[:max_chars]
        if len(buf) >= min_chars:
            passages.append(buf)
    return passages


def collect_source_passages(
    sources: list[SourceArticle],
    grounded_context: str = "",
    max_fetch_sources: int = 3,
    max_passages_per_source: int = 6,
) -> list[tuple[str, str | None]]:
    """Thu thập danh sách `(passage, source_url)` phục vụ kiểm chứng bằng model HF mã nguồn mở.

    Ưu tiên:
    1. Trích nội dung trực tiếp từ tối đa `max_fetch_sources` URL báo thật (bỏ qua redirect nội bộ).
    2. Bổ sung `snippet` từ grounding metadata và các đoạn trong `grounded_context`.
    """
    collected: list[tuple[str, str | None]] = []
    seen_passages: set[str] = set()

    def _add(text: str, url: str | None) -> None:
        cleaned = text.strip()
        if cleaned and cleaned not in seen_passages:
            seen_passages.add(cleaned)
            collected.append((cleaned, url))

    fetched = 0
    for src in sources:
        if src.snippet:
            for p in _split_into_passages(src.snippet):
                _add(p, src.url)

        if fetched >= max_fetch_sources:
            continue
        if any(host in src.url for host in _REDIRECT_HOSTS):
            continue
        try:
            html = trafilatura.fetch_url(src.url)
            extracted = trafilatura.extract(html, include_comments=False) if html else None
            if extracted:
                fetched += 1
                for p in _split_into_passages(extracted)[:max_passages_per_source]:
                    _add(p, src.url)
        except Exception:  # noqa: BLE001
            continue

    if grounded_context and "KHÔNG TÌM THẤY NGUỒN LIÊN QUAN" not in grounded_context.upper():
        default_url = sources[0].url if len(sources) == 1 else None
        for p in _split_into_passages(grounded_context)[:12]:
            _add(p, default_url)

    return collected
