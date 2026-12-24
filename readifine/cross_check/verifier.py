"""Đối chiếu từng nhận định với các nguồn đã tìm được và điều phối Luồng 2."""

from collections.abc import Callable

from google.genai import types
from pydantic import BaseModel

from readifine.config import get_settings
from readifine.cross_check.claims import extract_claims
from readifine.cross_check.gemini_client import get_client
from readifine.cross_check.search import find_related_sources
from readifine.schemas import Article, Claim, ClaimVerdict, CrossCheckReport, SourceArticle

StepCallback = Callable[[str], None]


class _VerificationPayload(BaseModel):
    verdicts: list[ClaimVerdict]
    overall_summary: str


def verify_claims(
    claims: list[Claim],
    sources: list[SourceArticle],
    grounded_context: str,
) -> tuple[list[ClaimVerdict], str]:
    """Dùng Gemini (structured output) để phán định từng nhận định theo nguồn đối chiếu."""
    client = get_client()
    model = get_settings().gemini_model

    claims_block = "\n".join(f"{i + 1}. {c.text}" for i, c in enumerate(claims))
    sources_block = (
        "\n".join(f"- {s.title}: {s.url}" for s in sources)
        if sources
        else "(Không tìm thấy URL nguồn đối chiếu cụ thể.)"
    )

    prompt = (
        "Bạn là chuyên gia kiểm chứng thông tin. Chỉ dựa trên phần 'Tóm tắt từ tìm kiếm' và "
        "'Danh sách nguồn' dưới đây, hãy đánh giá TỪNG nhận định:\n"
        "- 'supported': được các nguồn xác nhận khớp về sự kiện/số liệu.\n"
        "- 'contradicted': mâu thuẫn với thông tin từ các nguồn.\n"
        "- 'not_mentioned': không đủ thông tin trong các nguồn tìm được để kết luận.\n\n"
        "Với mỗi nhận định, ghi rõ bằng chứng ngắn gọn bằng tiếng Việt và liệt kê các URL "
        "liên quan từ danh sách nguồn (không tự bịa URL). Cuối cùng viết một đoạn "
        "`overall_summary` tóm tắt ngắn gọn kết quả đối chiếu.\n\n"
        f"### Danh sách nhận định:\n{claims_block}\n\n"
        f"### Danh sách nguồn:\n{sources_block}\n\n"
        f"### Tóm tắt từ tìm kiếm:\n{grounded_context[:8000]}"
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=_VerificationPayload,
            temperature=0.1,
        ),
    )

    if response.parsed is not None:
        payload = _VerificationPayload.model_validate(response.parsed)
    else:
        payload = _VerificationPayload.model_validate_json(response.text or "{}")
    return payload.verdicts, payload.overall_summary


def run_cross_check(
    article: Article,
    on_step: StepCallback | None = None,
    k_sources: int = 5,
) -> CrossCheckReport:
    """Chạy đầy đủ Luồng 2: trích nhận định → tìm nguồn → đối chiếu từng nhận định."""

    def _notify(msg: str) -> None:
        if on_step is not None:
            on_step(msg)

    _notify("Đang trích xuất các nhận định chính từ bài báo...")
    claims = extract_claims(article)
    if not claims:
        return CrossCheckReport(
            verdicts=[],
            sources=[],
            overall_summary="Không trích xuất được nhận định nào có thể kiểm chứng từ bài viết.",
        )

    _notify(f"Đã trích {len(claims)} nhận định. Đang tìm {k_sources} nguồn báo liên quan...")
    sources, grounded_context = find_related_sources(article, k=k_sources)

    _notify(
        f"Tìm thấy {len(sources)} nguồn. Đang đối chiếu từng nhận định với thông tin tìm được..."
    )
    verdicts, overall_summary = verify_claims(claims, sources, grounded_context)

    _notify("Hoàn tất đối chiếu nguồn!")
    return CrossCheckReport(
        verdicts=verdicts,
        sources=sources,
        overall_summary=overall_summary,
    )
