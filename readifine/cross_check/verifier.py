"""Đối chiếu từng nhận định với các nguồn đã tìm được và điều phối Luồng 2."""

from __future__ import annotations

from collections.abc import Callable

from google.genai import types
from pydantic import BaseModel

from readifine.config import get_settings
from readifine.cross_check.claims import extract_claims
from readifine.cross_check.gemini_client import generate_with_fallback
from readifine.cross_check.search import collect_source_passages, find_related_sources
from readifine.schemas import Article, Claim, ClaimVerdict, CrossCheckReport, SourceArticle

StepCallback = Callable[[str], None]


class _VerificationPayload(BaseModel):
    verdicts: list[ClaimVerdict]
    overall_summary: str


def has_hf_verifier() -> bool:
    """Kiểm tra xem module `hf_verifier.py` (từ nhánh Claude) đã sẵn sàng chưa."""
    try:
        from readifine.cross_check.hf_verifier import verify_claims_hf  # noqa: F401

        return True
    except ImportError:
        return False


def verify_claims(
    claims: list[Claim],
    sources: list[SourceArticle],
    grounded_context: str,
) -> tuple[list[ClaimVerdict], str]:
    """Dùng Gemini (structured output) để phán định từng nhận định theo nguồn đối chiếu."""
    no_evidence = (
        not sources
        and (
            not grounded_context.strip()
            or "KHÔNG TÌM THẤY NGUỒN LIÊN QUAN" in grounded_context.upper()
        )
    )
    if no_evidence:
        verdicts = [
            ClaimVerdict(
                claim=c.text,
                verdict="not_mentioned",
                evidence="Không tìm thấy nguồn báo chí liên quan để xác nhận hoặc bác bỏ.",
                source_urls=[],
            )
            for c in claims
        ]
        summary = (
            "Chưa tìm thấy bài báo chính thống nào đề cập trực tiếp tới sự kiện này. "
            "Cần thận trọng và kiểm tra lại sau."
        )
        return verdicts, summary

    allowed_urls = {s.url for s in sources}

    claims_block = "\n".join(f"{i + 1}. {c.text}" for i, c in enumerate(claims))
    sources_block = (
        "\n".join(
            f"- {s.title}: {s.url}" + (f" | Trích: {s.snippet}" if s.snippet else "")
            for s in sources
        )
        if sources
        else "(Không trích xuất được URL trực tiếp từ grounding metadata.)"
    )

    prompt = (
        "Bạn là chuyên gia kiểm chứng thông tin báo chí tiếng Việt. CHỈ dựa vào 'Danh sách nguồn' "
        "và 'Tóm tắt từ tìm kiếm' bên dưới (không dùng suy đoán ngoài tài liệu), hãy đánh giá "
        "TỪNG nhận định theo đúng thứ tự:\n"
        "- 'supported': các nguồn xác nhận khớp về chủ thể, sự kiện và con số/thời gian chính.\n"
        "- 'contradicted': thông tin hoặc số liệu từ các nguồn mâu thuẫn rõ ràng với nhận định.\n"
        "- 'not_mentioned': nguồn không nhắc tới chi tiết này hoặc không đủ căn cứ kết luận.\n\n"
        "Yêu cầu bắt buộc:\n"
        "1. Giữ nguyên nội dung `claim` từ danh sách nhận định.\n"
        "2. `evidence`: nêu 1–2 câu tiếng Việt chỉ rõ nguồn nói gì (kèm số liệu/ngày nếu có).\n"
        "3. `source_urls`: CHỈ chọn URL có thật trong 'Danh sách nguồn' (không rõ thì để []).\n"
        "4. `overall_summary`: tổng kết 2–3 câu tiếng Việt về mức độ khớp với các nguồn.\n\n"
        f"### Danh sách nhận định:\n{claims_block}\n\n"
        f"### Danh sách nguồn:\n{sources_block}\n\n"
        f"### Tóm tắt từ tìm kiếm:\n{grounded_context[:8000]}"
    )

    response = generate_with_fallback(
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

    # Lọc bỏ mọi URL không nằm trong danh sách nguồn thật để chống hallucination URL.
    cleaned_verdicts = [
        ClaimVerdict(
            claim=v.claim,
            verdict=v.verdict,
            evidence=v.evidence,
            source_urls=[u for u in v.source_urls if u in allowed_urls],
        )
        for v in payload.verdicts
    ]
    return cleaned_verdicts, payload.overall_summary


def verify_claims_with_hf_sources(
    claims: list[Claim],
    sources: list[SourceArticle],
    grounded_context: str = "",
    reference_text: str = "",
    on_step: StepCallback | None = None,
    top_k: int = 3,
) -> list[ClaimVerdict]:
    """Chạy kiểm chứng mã nguồn mở (`bge-m3` → `bge-reranker-v2-m3` → NLI) từ `hf_verifier.py`."""
    from readifine.cross_check.hf_verifier import verify_claims_hf

    if on_step is not None:
        on_step("Đang trích đoạn văn từ các nguồn đối chiếu cho pipeline HF...")

    passage_pairs = collect_source_passages(sources, grounded_context=grounded_context)
    if reference_text.strip():
        from readifine.cross_check.search import _split_into_passages

        for p in _split_into_passages(reference_text):
            passage_pairs.append((p, None))

    passages = [p for p, _ in passage_pairs]
    url_by_passage = {p: u for p, u in passage_pairs if u}

    if on_step is not None:
        on_step(
            f"Đang chạy bge-m3 + bge-reranker-v2-m3 + NLI ({get_settings().nli_model}) "
            f"trên {len(passages)} đoạn bằng chứng..."
        )

    raw_verdicts = verify_claims_hf(claims, passages, top_k=top_k, on_step=on_step)
    enriched: list[ClaimVerdict] = []
    for v in raw_verdicts:
        matched_url = url_by_passage.get(v.evidence)
        urls = list(v.source_urls)
        if matched_url and matched_url not in urls:
            urls.append(matched_url)
        enriched.append(
            ClaimVerdict(
                claim=v.claim,
                verdict=v.verdict,
                evidence=v.evidence,
                source_urls=urls,
            )
        )
    return enriched


def run_cross_check(
    article: Article,
    on_step: StepCallback | None = None,
    k_sources: int = 5,
) -> CrossCheckReport:
    """Chạy đầy đủ Luồng 2: trích nhận định → tìm nguồn → đối chiếu từng nhận định."""
    report, _, _ = run_cross_check_with_context(article, on_step=on_step, k_sources=k_sources)
    return report


def run_cross_check_with_context(
    article: Article,
    on_step: StepCallback | None = None,
    k_sources: int = 5,
    extra_context: str = "",
) -> tuple[CrossCheckReport, list[Claim], str]:
    """Chạy Luồng 2 và trả kèm `(claims, grounded_context)` để tái sử dụng cho `hf_verifier`."""

    def _notify(msg: str) -> None:
        if on_step is not None:
            on_step(msg)

    _notify("Đang trích xuất các nhận định chính từ bài báo...")
    claims = extract_claims(article)
    if not claims:
        empty = CrossCheckReport(
            verdicts=[],
            sources=[],
            overall_summary="Không trích xuất được nhận định nào có thể kiểm chứng từ bài viết.",
        )
        return empty, [], ""

    _notify(f"Đã trích {len(claims)} nhận định. Đang tìm {k_sources} nguồn báo liên quan...")
    sources, grounded_context = find_related_sources(article, k=k_sources)
    if extra_context.strip():
        combined_ctx = (
            f"{grounded_context}\n\nNguồn đối chiếu bổ sung:\n{extra_context.strip()}".strip()
        )
    else:
        combined_ctx = grounded_context

    _notify(
        f"Tìm thấy {len(sources)} nguồn. Đang đối chiếu từng nhận định với thông tin tìm được..."
    )
    verdicts, overall_summary = verify_claims(claims, sources, combined_ctx)

    _notify("Hoàn tất đối chiếu nguồn!")
    report = CrossCheckReport(
        verdicts=verdicts,
        sources=sources,
        overall_summary=overall_summary,
    )
    return report, claims, combined_ctx
