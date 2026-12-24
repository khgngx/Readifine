"""Pydantic schemas dùng chung trong toàn bộ pipeline."""

from typing import Literal

from pydantic import BaseModel, Field


class Article(BaseModel):
    """Bài báo sau khi trích xuất từ URL hoặc văn bản người dùng dán vào."""

    url: str | None = None
    title: str
    text: str
    published: str | None = None
    source: str | None = None


class Signal(BaseModel):
    """Một tín hiệu đánh giá trong Luồng 1 (kiểm tra logic nội tại)."""

    name: str
    score: float | None = Field(default=None, ge=0.0, le=1.0)
    explanation: str


class LogicReport(BaseModel):
    """Báo cáo tổng hợp của Luồng 1."""

    signals: list[Signal]
    credibility_score: float | None = Field(default=None, ge=0.0, le=1.0)
    summary: str


class Claim(BaseModel):
    """Một nhận định có thể kiểm chứng được rút ra từ bài báo."""

    text: str


class SourceArticle(BaseModel):
    """Một bài báo liên quan tìm được qua Google Search Grounding."""

    title: str
    url: str
    snippet: str | None = None


VerdictType = Literal["supported", "contradicted", "not_mentioned"]


class ClaimVerdict(BaseModel):
    """Kết quả đối chiếu một nhận định với các nguồn bên ngoài."""

    claim: str
    verdict: VerdictType
    evidence: str
    source_urls: list[str] = Field(default_factory=list)


class CrossCheckReport(BaseModel):
    """Báo cáo tổng hợp của Luồng 2."""

    verdicts: list[ClaimVerdict]
    sources: list[SourceArticle]
    overall_summary: str
