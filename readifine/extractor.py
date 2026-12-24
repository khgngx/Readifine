"""Trích xuất nội dung bài báo từ URL hoặc văn bản thuần."""

import json
from urllib.parse import urlparse

import trafilatura

from readifine.schemas import Article


def extract_from_url(url: str) -> Article:
    """Tải và trích xuất bài báo từ URL bằng trafilatura."""
    cleaned_url = url.strip()
    if not cleaned_url.startswith(("http://", "https://")):
        raise ValueError("URL phải bắt đầu bằng http:// hoặc https://.")

    downloaded = trafilatura.fetch_url(cleaned_url)
    if not downloaded:
        raise ValueError(
            "Không tải được nội dung từ URL này. Trang có thể chặn bot hoặc đường dẫn không hợp lệ."
        )

    raw_json = trafilatura.extract(
        downloaded,
        url=cleaned_url,
        output_format="json",
        with_metadata=True,
        include_comments=False,
        include_tables=False,
    )
    if not raw_json:
        raise ValueError(
            "Không trích xuất được nội dung bài báo từ trang này. "
            "Hãy thử chuyển sang tab 'Dán nội dung'."
        )

    data = json.loads(raw_json)
    text = (data.get("text") or "").strip()
    if not text:
        raise ValueError("Nội dung bài báo trống sau khi trích xuất.")

    title = (data.get("title") or "").strip() or text.splitlines()[0][:160]
    source = (data.get("sitename") or "").strip() or urlparse(cleaned_url).netloc or None
    published = (data.get("date") or "").strip() or None

    # Loại dòng đầu nếu trafilatura lặp lại đúng tiêu đề trong thân bài
    body_lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(body_lines) > 1 and body_lines[0].lower() == title.lower():
        text = "\n".join(body_lines[1:]).strip()

    if len(text.split()) < 35 or "báo tiếng việt nhiều người xem nhất" in title.lower():
        raise ValueError(
            "URL này có vẻ đã chuyển hướng về trang chủ hoặc không còn bài viết chi tiết. "
            "Hãy kiểm tra lại đường dẫn hoặc dán trực tiếp nội dung bài báo."
        )

    return Article(
        url=cleaned_url,
        title=title,
        text=text,
        published=published,
        source=source,
    )


def extract_from_text(text: str, title: str | None = None) -> Article:
    """Tạo Article từ văn bản người dùng dán trực tiếp."""
    cleaned_text = text.strip()
    if not cleaned_text:
        raise ValueError("Vui lòng nhập nội dung bài báo trước khi phân tích.")

    lines = [line.strip() for line in cleaned_text.splitlines() if line.strip()]
    if not lines:
        raise ValueError("Nội dung bài báo không chứa văn bản hợp lệ.")

    resolved_title = (title or "").strip()
    body = cleaned_text
    if not resolved_title:
        resolved_title = lines[0][:200]
        if len(lines) > 1:
            body = "\n".join(lines[1:])

    return Article(
        url=None,
        title=resolved_title,
        text=body,
        published=None,
        source="Văn bản nhập tay",
    )
