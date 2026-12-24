"""Unit test cho các Pydantic schema cơ bản."""

from readifine.schemas import (
    Article,
    ClaimVerdict,
    CrossCheckReport,
    LogicReport,
    Signal,
    SourceArticle,
)


def test_schemas_instantiation() -> None:
    article = Article(
        url="https://example.com/news",
        title="Tiêu đề mẫu",
        text="Nội dung mẫu",
        published="2026-12-24",
        source="example.com",
    )
    signal = Signal(name="Kiểm tra", score=0.8, explanation="Ổn")
    logic = LogicReport(signals=[signal], credibility_score=0.8, summary="Tốt")
    verdict = ClaimVerdict(
        claim="Nhận định A",
        verdict="supported",
        evidence="Khớp với nguồn báo.",
        source_urls=["https://example.com/source1"],
    )
    cross = CrossCheckReport(
        verdicts=[verdict],
        sources=[SourceArticle(title="Nguồn 1", url="https://example.com/source1")],
        overall_summary="Khớp",
    )

    assert article.source == "example.com"
    assert logic.credibility_score == 0.8
    assert cross.verdicts[0].verdict == "supported"
