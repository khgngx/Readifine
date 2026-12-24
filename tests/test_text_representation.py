"""Unit test cho mô-đun Biểu diễn Văn bản (BoW, N-Grams, TF-IDF, Cosine VSM, t-SNE/PCA)."""

from readifine.demo_presets import DEMO_PRESETS
from readifine.logic_check.text_representation import analyze_text_representation
from readifine.schemas import ClaimVerdict, CrossCheckReport, SourceArticle


def test_analyze_text_representation_computes_bow_tfidf_vsm_and_tsne() -> None:
    preset = DEMO_PRESETS[0]
    cross = CrossCheckReport(
        verdicts=[
            ClaimVerdict(
                claim="Dự án nâng cấp cầu Hữu nghị Tân Nam lên 8 làn xe với vốn hơn 186 tỷ đồng.",
                verdict="supported",
                evidence="Tổng vốn đầu tư hơn 186 tỷ đồng, quy mô 8 làn xe rộng 45 m.",
                source_urls=["https://dantri.com.vn/bai-1.htm"],
            ),
            ClaimVerdict(
                claim="Toàn tuyến dự án dài hơn 313 m tại cửa khẩu quốc tế Tân Nam.",
                verdict="supported",
                evidence="Chiều dài toàn tuyến đạt 313,25 m nối Tây Ninh và Campuchia.",
                source_urls=["https://sggp.org.vn/bai-2.htm"],
            ),
        ],
        sources=[SourceArticle(title="Dân Trí", url="https://dantri.com.vn/bai-1.htm")],
        overall_summary="Khớp",
    )

    rep = analyze_text_representation(article=preset.article, diagnostics=None, cross_report=cross)

    assert rep.preprocessing.raw_token_count > rep.preprocessing.retained_content_token_count
    assert rep.preprocessing.stopword_removed_count > 0
    assert rep.preprocessing.bow_matrix_shape[0] >= 3
    assert rep.preprocessing.ngram_vocab_size >= rep.preprocessing.bow_matrix_shape[1]
    assert len(rep.top_terms) >= 5
    assert all(0.0 <= row.tfidf_cosine <= 1.0001 for row in rep.vsm_vs_dl)
    assert "t-SNE" in rep.projection_method
    assert len(rep.points_2d) >= 6
