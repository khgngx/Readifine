"""Tìm kiếm bài báo liên quan bằng Gemini Search Grounding (có fallback RSS + trafilatura)."""

from __future__ import annotations

import html
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import trafilatura
from google.genai import types

from readifine.cross_check.cache import normalize_url
from readifine.cross_check.gemini_client import generate_with_fallback
from readifine.schemas import Article, SourceArticle

_REDIRECT_HOSTS = ("vertexaisearch.cloud.google.com", "news.google.com")
_SYNDICATION_HOSTS = ("msn.com",)
_TRUSTED_VN_DOMAINS = (
    "vnexpress.net",
    "tuoitre.vn",
    "thanhnien.vn",
    "dantri.com.vn",
    "vtv.vn",
    "vietnamplus.vn",
    "baochinhphu.vn",
    "baotintuc.vn",
    "laodong.vn",
    "sggp.org.vn",
    "vietnamnet.vn",
    "nhandan.vn",
    "qdnd.vn",
    "vov.vn",
    "znews.vn",
    "plo.vn",
    "nld.com.vn",
    "tienphong.vn",
    "dangcongsan.vn",
)


def _clean_html_text(raw: str) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw or ""))
    return re.sub(r"\s+", " ", text).strip()


def _search_query_from_title(title: str) -> str:
    cleaned = re.sub(r"[^\w\sÀ-ỹ.,/-]", " ", title)
    words = cleaned.split()
    return " ".join(words[:14]).strip()


def _is_same_article_title(
    orig_title: str, cand_title: str, orig_host: str, cand_host: str
) -> bool:
    """Kiểm tra tiêu đề ứng viên có phải chính bài gốc (hoặc bản đăng lại y nguyên) không."""
    t1 = re.sub(r"\s+", " ", orig_title.strip().lower())
    t2_raw = re.split(r"\s+[-|–]\s+", cand_title.strip())[0]
    t2 = re.sub(r"\s+", " ", t2_raw.strip().lower())
    if not t1 or not t2:
        return False
    if orig_host and orig_host == cand_host and (t1 == t2 or t1 in t2 or t2 in t1):
        return True
    if any(h in cand_host for h in _SYNDICATION_HOSTS) and (t1 == t2 or t1 in t2):
        return True
    return False


def _resolve_redirect_url(url: str, timeout: int = 4) -> str:
    """Giải URL chuyển hướng (ví dụ vertexaisearch) về URL bài báo thật nếu có thể."""
    if "vertexaisearch.cloud.google.com" not in url:
        return url
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            return resp.geturl() or url
    except Exception:  # noqa: BLE001
        return url


def _fetch_bing_news_rss(query: str, timeout: int = 8) -> list[SourceArticle]:
    q = urllib.parse.quote(query)
    rss_url = f"https://www.bing.com/news/search?q={q}&format=rss&mkt=vi-VN"
    req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)  # noqa: S314
    results: list[SourceArticle] = []
    for item in root.findall("./channel/item"):
        title = _clean_html_text(item.findtext("title") or "")
        raw_link = (item.findtext("link") or "").strip()
        if not raw_link:
            continue
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(raw_link).query)
        real_url = (qs.get("url", [raw_link])[0] or "").strip()
        desc = _clean_html_text(item.findtext("description") or "")
        if real_url:
            results.append(
                SourceArticle(
                    title=title or real_url,
                    url=real_url,
                    snippet=desc[:320] if desc else None,
                )
            )
    return results


def _fetch_google_news_rss(query: str, timeout: int = 8) -> list[SourceArticle]:
    q = urllib.parse.quote(query)
    rss_url = f"https://news.google.com/rss/search?q={q}&hl=vi&gl=VN&ceid=VN:vi"
    req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)  # noqa: S314
    results: list[SourceArticle] = []
    for item in root.findall("./channel/item"):
        title = _clean_html_text(item.findtext("title") or "")
        link = (item.findtext("link") or "").strip()
        src_el = item.find("source")
        src_name = _clean_html_text(src_el.text if src_el is not None and src_el.text else "")
        desc = _clean_html_text(item.findtext("description") or "")
        snippet = f"[{src_name}] {desc}".strip() if src_name else desc
        if link:
            results.append(
                SourceArticle(
                    title=title or link,
                    url=link,
                    snippet=snippet[:320] if snippet else None,
                )
            )
    return results


def search_news_rss_fallback(article: Article, k: int = 5) -> tuple[list[SourceArticle], str]:
    """Tìm nguồn báo tiếng Việt qua Bing/Google News RSS + trích nội dung bằng trafilatura."""
    query = _search_query_from_title(article.title)
    if not query:
        return [], ""

    orig_norm = normalize_url(article.url) if article.url else None
    orig_host = urllib.parse.urlparse(orig_norm).netloc if orig_norm else ""

    candidates: list[SourceArticle] = []
    for fetcher in (_fetch_bing_news_rss, _fetch_google_news_rss):
        try:
            candidates.extend(fetcher(query))
        except Exception:  # noqa: BLE001
            continue
        if len(candidates) >= k * 2:
            break

    def _priority(src: SourceArticle) -> int:
        host = urllib.parse.urlparse(src.url).netloc.lower()
        if any(host == d or host.endswith(f".{d}") for d in _TRUSTED_VN_DOMAINS):
            return 0
        if any(h in host for h in _SYNDICATION_HOSTS):
            return 2
        return 1

    candidates.sort(key=_priority)

    sources: list[SourceArticle] = []
    seen_urls: set[str] = set()
    for cand in candidates:
        norm = normalize_url(cand.url)
        host = urllib.parse.urlparse(norm).netloc
        if norm in seen_urls or (orig_norm and norm == orig_norm):
            continue
        if _is_same_article_title(article.title, cand.title, orig_host, host):
            continue
        seen_urls.add(norm)
        sources.append(cand)
        if len(sources) >= k:
            break

    context_blocks: list[str] = []
    fetched = 0
    for src in sources:
        body_excerpt = ""
        if fetched < 4 and not any(h in src.url for h in _REDIRECT_HOSTS):
            try:
                downloaded = trafilatura.fetch_url(src.url)
                extracted = (
                    trafilatura.extract(downloaded, include_comments=False) if downloaded else None
                )
                if extracted:
                    fetched += 1
                    body_excerpt = extracted[:1400].strip()
            except Exception:  # noqa: BLE001
                body_excerpt = ""
        summary_piece = body_excerpt or (src.snippet or "")
        if summary_piece:
            context_blocks.append(f"Nguồn: {src.title} ({src.url})\n{summary_piece}")

    return sources, "\n\n".join(context_blocks)


def find_related_sources(article: Article, k: int = 5) -> tuple[list[SourceArticle], str]:
    """Tìm tối đa k bài báo liên quan qua Gemini Grounding; tự chuyển sang RSS nếu hết quota."""
    sources: list[SourceArticle] = []
    grounded_context = ""

    try:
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
            f"- Giữ nguyên các con số, mốc ngày giờ, tên người, tên cơ quan, địa điểm.\n"
            f"- Nếu không tìm thấy nguồn đáng tin nào, ghi rõ 'KHÔNG TÌM THẤY NGUỒN LIÊN QUAN'.\n\n"
            f"Tiêu đề bài cần kiểm: {article.title}\n"
            f"Trích đoạn:\n{article.text[:1500]}"
        )

        response = generate_with_fallback(
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[types.Tool(google_search=types.GoogleSearch())],
                temperature=0.2,
            ),
        )

        orig_norm = normalize_url(article.url) if article.url else None
        orig_host = urllib.parse.urlparse(orig_norm).netloc if orig_norm else ""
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
                raw_url = (getattr(web, "uri", None) or "").strip()
                title = (getattr(web, "title", None) or "").strip() or raw_url
                if not raw_url:
                    continue
                url = _resolve_redirect_url(raw_url)
                norm = normalize_url(url)
                cand_host = urllib.parse.urlparse(norm).netloc
                if norm in seen_urls or (orig_norm and norm == orig_norm):
                    continue
                if _is_same_article_title(article.title, title, orig_host, cand_host):
                    continue
                seen_urls.add(norm)
                snippets = chunk_snippets.get(idx, [])
                snippet = " ".join(dict.fromkeys(snippets))[:320] if snippets else None
                sources.append(SourceArticle(title=title, url=url, snippet=snippet))
                if len(sources) >= k:
                    break

        grounded_context = (response.text or "").strip()
    except Exception:  # noqa: BLE001
        sources = []
        grounded_context = ""

    if sources or (
        grounded_context and "KHÔNG TÌM THẤY NGUỒN LIÊN QUAN" not in grounded_context.upper()
    ):
        return sources, grounded_context

    return search_news_rss_fallback(article, k=k)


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
    """Thu thập danh sách `(passage, source_url)` phục vụ kiểm chứng bằng model HF mã nguồn mở."""
    collected: list[tuple[str, str | None]] = []
    seen_passages: set[str] = set()

    def _add(text: str, url: str | None) -> None:
        cleaned = text.strip()
        if cleaned and cleaned not in seen_passages:
            seen_passages.add(cleaned)
            collected.append((cleaned, url))

    fetched = 0
    for src in sources:
        resolved_url = _resolve_redirect_url(src.url)
        is_redirect = any(host in resolved_url for host in _REDIRECT_HOSTS)
        if fetched < max_fetch_sources and not is_redirect:
            try:
                raw_html = trafilatura.fetch_url(resolved_url)
                extracted = (
                    trafilatura.extract(raw_html, include_comments=False) if raw_html else None
                )
                if extracted:
                    fetched += 1
                    for p in _split_into_passages(extracted)[:max_passages_per_source]:
                        _add(p, src.url)
                    continue
            except Exception:  # noqa: BLE001
                pass

        if src.snippet:
            for p in _split_into_passages(src.snippet):
                _add(p, src.url)

    # Chỉ dùng văn bản tổng hợp của Gemini làm fallback cuối khi không tải được đoạn bài báo thật.
    if (
        not collected
        and grounded_context
        and "KHÔNG TÌM THẤY NGUỒN LIÊN QUAN" not in grounded_context.upper()
    ):
        default_url = sources[0].url if len(sources) == 1 else None
        for p in _split_into_passages(grounded_context)[:12]:
            _add(p, default_url)

    return collected
