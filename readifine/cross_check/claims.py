"""Trích xuất các nhận định chính có thể kiểm chứng từ bài báo bằng Gemini."""

from google.genai import types
from pydantic import TypeAdapter

from readifine.config import get_settings
from readifine.cross_check.gemini_client import get_client
from readifine.schemas import Article, Claim

_CLAIMS_ADAPTER = TypeAdapter(list[Claim])


def extract_claims(article: Article, max_claims: int = 6) -> list[Claim]:
    """Trích 5–7 nhận định thực tế (atomic facts/claims) quan trọng nhất từ bài báo."""
    client = get_client()
    model = get_settings().gemini_model

    published_note = f"Ngày đăng bài gốc: {article.published}\n" if article.published else ""
    prompt = (
        f"Bạn là biên tập viên kiểm chứng tin tức tiếng Việt.\n"
        f"Hãy đọc bài báo dưới đây và trích xuất tối đa {max_claims} nhận định thực tế "
        f"(atomic claims) quan trọng nhất, CỤ THỂ và CÓ THỂ KIỂM CHỨNG ĐƯỢC.\n"
        f"Quy tắc bắt buộc:\n"
        f"1. Mỗi nhận định là MỘT câu tiếng Việt hoàn chỉnh, độc lập (ghi rõ tên người, tổ chức, "
        f"địa điểm, mốc thời gian, con số; KHÔNG dùng đại từ mơ hồ như 'ông này', 'đơn vị trên', "
        f"'sự việc đó').\n"
        f"2. Không gộp hai sự kiện rời rạc vào cùng một câu.\n"
        f"3. Bỏ qua bình luận cảm tính, dự đoán tương lai chưa xảy ra "
        f"hoặc câu mở đầu sáo rỗng.\n\n"
        f"{published_note}"
        f"Tiêu đề: {article.title}\n"
        f"Nội dung:\n{article.text[:6000]}"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=list[Claim],
            temperature=0.1,
        ),
    )

    if response.parsed is not None:
        claims = _CLAIMS_ADAPTER.validate_python(response.parsed)
    else:
        claims = _CLAIMS_ADAPTER.validate_json(response.text or "[]")
    return [Claim(text=c.text.strip()) for c in claims if c.text and c.text.strip()][:max_claims]
