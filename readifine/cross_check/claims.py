"""Trích xuất các nhận định chính có thể kiểm chứng từ bài báo bằng Gemini."""

from google.genai import types
from pydantic import TypeAdapter

from readifine.config import get_settings
from readifine.cross_check.gemini_client import get_client
from readifine.schemas import Article, Claim

_CLAIMS_ADAPTER = TypeAdapter(list[Claim])


def extract_claims(article: Article, max_claims: int = 7) -> list[Claim]:
    """Trích 5–8 nhận định thực tế (facts/claims) quan trọng nhất từ bài báo."""
    client = get_client()
    model = get_settings().gemini_model

    prompt = (
        f"Bạn là biên tập viên kiểm chứng tin tức tiếng Việt.\n"
        f"Hãy đọc bài báo dưới đây và trích xuất tối đa {max_claims} nhận định quan trọng, "
        f"cụ thể và CÓ THỂ KIỂM CHỨNG ĐƯỢC (ai, làm gì, ở đâu, khi nào, số liệu bao nhiêu). "
        f"Bỏ qua ý kiến chủ quan chung chung. Trả về bằng tiếng Việt ngắn gọn, "
        f"mỗi mục là một câu.\n\n"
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
        return _CLAIMS_ADAPTER.validate_python(response.parsed)
    return _CLAIMS_ADAPTER.validate_json(response.text or "[]")
