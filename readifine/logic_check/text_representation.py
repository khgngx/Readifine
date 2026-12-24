"""Mô-đun Biểu diễn Văn bản (Text Representation) bám sát giáo trình NLP:
- Tiền xử lý: Tokenization, Stopword Removal (so sánh Classical BoW vs Deep Learning)
- Basic Vectorization: One-Hot / Bag-of-Words (`CountVectorizer`), Bag-of-N-Grams `(1, 3)`,
  TF-IDF (`TfidfVectorizer`)
- Vector Space Model (VSM): Cosine Similarity cos(theta) = (A . B) / (||A||_2 * ||B||_2)
- Giảm chiều trực quan hóa không gian vector 2D (`t-SNE` / `PCA` từ `scikit-learn`).
"""

from __future__ import annotations

import re

import numpy as np
from pydantic import BaseModel, Field
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.manifold import TSNE
from sklearn.metrics.pairwise import cosine_similarity

from readifine.logic_check.diagnostics import ArticleDiagnostics
from readifine.schemas import Article, CrossCheckReport

# Danh sách từ dừng (Stop Words) tiếng Việt phổ biến dùng cho BoW / TF-IDF cổ điển.
# Lưu ý học thuật: KHÔNG loại bỏ stop words ở nhánh Deep Learning (mDeBERTa NLI / ELECTRA NER)
# vì các từ như "không", "chưa", "đã", "chỉ" quyết định quan hệ suy luận và phủ định.
VIETNAMESE_STOPWORDS: frozenset[str] = frozenset(
    {
        "của",
        "và",
        "các",
        "những",
        "là",
        "được",
        "tại",
        "trong",
        "cho",
        "với",
        "trên",
        "này",
        "đó",
        "đã",
        "đang",
        "sẽ",
        "có",
        "một",
        "như",
        "về",
        "từ",
        "theo",
        "khi",
        "đến",
        "vào",
        "ra",
        "lên",
        "xuống",
        "cũng",
        "nhưng",
        "hoặc",
        "hay",
        "vì",
        "do",
        "bởi",
        "nếu",
        "thì",
        "mà",
        "để",
        "qua",
        "sau",
        "trước",
        "giữa",
        "cùng",
        "nhiều",
        "ít",
        "rất",
        "hơn",
        "nhất",
        "toàn",
        "bộ",
        "việc",
        "người",
        "cái",
        "chiếc",
    }
)


class PreprocessingComparison(BaseModel):
    """Thống kê bước Tiền xử lý & Stopword Removal (Mục 2 giáo trình)."""

    raw_char_count: int
    raw_token_count: int
    unique_vocab_size: int
    stopword_removed_count: int
    retained_content_token_count: int
    sample_removed_stopwords: list[str] = Field(default_factory=list)
    bow_matrix_shape: tuple[int, int]
    bow_sparsity_pct: float
    ngram_vocab_size: int


class TfidfTermRow(BaseModel):
    """Một đặc trưng từ / cụm N-gram trích xuất bằng BoW + TF-IDF (Mục 6.2 – 6.4)."""

    term: str
    ngram_order: int
    bow_count: int
    tf: float
    idf: float
    tfidf_max: float


class ParagraphVsmComparisonRow(BaseModel):
    """So sánh độ tương đồng VSM TF-IDF Cosine vs Deep Learning NLI theo từng đoạn."""

    label: str
    preview: str
    tfidf_cosine: float
    ngram_cosine: float
    dl_nli_entailment: float


class EmbeddingPoint2D(BaseModel):
    """Một điểm văn bản chiếu xuống mặt phẳng 2D bằng t-SNE / PCA (Mục 9 giáo trình)."""

    label: str
    category: str
    preview: str
    x: float
    y: float
    cosine_to_title: float


class TextRepresentationReport(BaseModel):
    """Báo cáo tổng hợp các thuật toán Biểu diễn Văn bản ứng dụng trực tiếp trên bài báo."""

    preprocessing: PreprocessingComparison
    top_terms: list[TfidfTermRow]
    vsm_vs_dl: list[ParagraphVsmComparisonRow]
    projection_method: str
    points_2d: list[EmbeddingPoint2D]


def _tokenize_vi_words(text: str) -> list[str]:
    return [w.lower() for w in re.findall(r"\b[a-zA-ZÀ-ỹ0-9]{2,}\b", text)]


def _split_article_paragraphs(article: Article) -> list[str]:
    norm_title = re.sub(r"\s+", " ", article.title.strip().lower())
    paras = [
        re.sub(r"\s+", " ", p).strip()
        for p in re.split(r"\n+", article.text)
        if len(p.strip()) >= 25
    ]
    paras = [p for p in paras if re.sub(r"\s+", " ", p.lower()) != norm_title][:7]
    if not paras and article.text.strip():
        words = article.text.split()
        paras = [" ".join(words[i : i + 90]) for i in range(0, min(len(words), 450), 90)]
    return paras or [article.text.strip() or article.title.strip()]


def analyze_text_representation(
    article: Article,
    diagnostics: ArticleDiagnostics | None = None,
    cross_report: CrossCheckReport | None = None,
) -> TextRepresentationReport:
    """Chạy trực tiếp các thuật toán BoW, Bag-of-N-grams, TF-IDF, Cosine VSM và t-SNE/PCA."""
    full_text = f"{article.title}\n{article.text}".strip()
    all_tokens = _tokenize_vi_words(full_text)
    removed_sw = [t for t in all_tokens if t in VIETNAMESE_STOPWORDS]
    content_tokens = [t for t in all_tokens if t not in VIETNAMESE_STOPWORDS]

    paragraphs = _split_article_paragraphs(article)
    # Tập tài liệu cục bộ (local mini-corpus): D0 = Tiêu đề, D1..Dk = các đoạn văn trong bài
    corpus_docs = [article.title.strip(), *paragraphs]

    token_pattern = r"(?u)\b[a-zA-ZÀ-ỹ0-9]{2,}\b"
    stop_list = sorted(VIETNAMESE_STOPWORDS)

    # 1. Bag of Words (CountVectorizer, unigram) -> đo kích thước từ vựng |V| và độ thưa (sparsity)
    bow_vec = CountVectorizer(token_pattern=token_pattern, stop_words=stop_list)
    try:
        bow_mat = bow_vec.fit_transform(corpus_docs)
    except ValueError:
        bow_vec = CountVectorizer(token_pattern=token_pattern)
        bow_mat = bow_vec.fit_transform(corpus_docs)

    total_cells = max(1, bow_mat.shape[0] * bow_mat.shape[1])
    sparsity_pct = round((1.0 - (bow_mat.nnz / total_cells)) * 100.0, 1)

    # 2. Bag of N-Grams (ngram_range=(1, 3) như đúng Mục 6.3 trong tài liệu môn học)
    bon_vec = CountVectorizer(
        token_pattern=token_pattern,
        stop_words=stop_list,
        ngram_range=(1, 3),
    )
    try:
        bon_mat = bon_vec.fit_transform(corpus_docs)
    except ValueError:
        bon_vec = CountVectorizer(token_pattern=token_pattern, ngram_range=(1, 3))
        bon_mat = bon_vec.fit_transform(corpus_docs)

    # 3. TF-IDF (ngram_range=(1, 2) để trích cả từ đơn và cụm từ khóa 2 âm tiết tiếng Việt)
    tfidf_vec = TfidfVectorizer(
        token_pattern=token_pattern,
        stop_words=stop_list,
        ngram_range=(1, 2),
        norm="l2",
        smooth_idf=False,
    )
    try:
        tfidf_mat = tfidf_vec.fit_transform(corpus_docs)
    except ValueError:
        tfidf_vec = TfidfVectorizer(token_pattern=token_pattern, ngram_range=(1, 2))
        tfidf_mat = tfidf_vec.fit_transform(corpus_docs)

    # Tính bảng đặc trưng Top 12 TF-IDF (kèm BoW count, TF thực tế trên toàn bài và IDF)
    vocab_names = tfidf_vec.get_feature_names_out()
    idf_values = tfidf_vec.idf_
    # Đếm tần suất xuất hiện trên toàn bài (gộp các đoạn) cho từng term trong tfidf_vec
    count_for_tfidf = CountVectorizer(
        token_pattern=token_pattern,
        vocabulary=tfidf_vec.vocabulary_,
        ngram_range=(1, 2),
    ).fit_transform([full_text])
    raw_counts = np.asarray(count_for_tfidf.sum(axis=0)).ravel()
    denom_words = max(1, len(content_tokens))
    max_tfidf_per_term = np.asarray(tfidf_mat.max(axis=0).todense()).ravel()

    ranked_indices = np.argsort(max_tfidf_per_term)[::-1]
    top_terms: list[TfidfTermRow] = []
    for idx in ranked_indices:
        bow_c = int(raw_counts[idx])
        if bow_c <= 0:
            continue
        term_str = str(vocab_names[idx])
        top_terms.append(
            TfidfTermRow(
                term=term_str,
                ngram_order=len(term_str.split()),
                bow_count=bow_c,
                tf=round(bow_c / denom_words, 4),
                idf=round(float(idf_values[idx]), 4),
                tfidf_max=round(float(max_tfidf_per_term[idx]), 4),
            )
        )
        if len(top_terms) >= 12:
            break

    # 4. Độ tương tự Cosine trong VSM (Tiêu đề D0 vs từng Đoạn D1..Dk) so với Deep Learning NLI
    title_tfidf = tfidf_mat[0:1]
    para_tfidf = tfidf_mat[1:]
    tfidf_sims = cosine_similarity(title_tfidf, para_tfidf).ravel()

    title_bon = bon_mat[0:1]
    para_bon = bon_mat[1:]
    bon_sims = cosine_similarity(title_bon, para_bon).ravel()

    nli_by_idx: dict[int, float] = {}
    if diagnostics is not None:
        for r in diagnostics.paragraphs_nli:
            nli_by_idx[r.index] = r.entailment

    vsm_vs_dl: list[ParagraphVsmComparisonRow] = []
    for i, para in enumerate(paragraphs, start=1):
        vsm_vs_dl.append(
            ParagraphVsmComparisonRow(
                label=f"Đoạn {i}",
                preview=(para[:130] + "…") if len(para) > 130 else para,
                tfidf_cosine=round(float(tfidf_sims[i - 1]), 4),
                ngram_cosine=round(float(bon_sims[i - 1]), 4),
                dl_nli_entailment=round(float(nli_by_idx.get(i, 0.0)), 4),
            )
        )

    # 5. Giảm chiều trực quan hóa Embeddings / Vectors 2D (t-SNE / PCA — Mục 9 giáo trình)
    proj_texts: list[str] = [article.title.strip()]
    proj_labels: list[str] = ["Tiêu đề"]
    proj_cats: list[str] = ["Tiêu đề bài báo"]

    for i, para in enumerate(paragraphs, start=1):
        proj_texts.append(para)
        proj_labels.append(f"Đoạn {i}")
        proj_cats.append("Đoạn văn thân bài")

    if cross_report is not None:
        for idx, v in enumerate(cross_report.verdicts[:6], start=1):
            proj_texts.append(v.claim)
            proj_labels.append(f"Claim #{idx}")
            proj_cats.append("Nhận định (Claim)")
            if v.evidence and len(v.evidence.strip()) >= 25:
                proj_texts.append(v.evidence)
                proj_labels.append(f"Bằng chứng #{idx}")
                proj_cats.append("Bằng chứng nguồn ngoài")

    proj_vec = TfidfVectorizer(token_pattern=token_pattern, ngram_range=(1, 2))
    proj_mat = proj_vec.fit_transform(proj_texts).toarray()
    cos_to_title = cosine_similarity(proj_mat[0:1], proj_mat).ravel()

    n_samples, n_feats = proj_mat.shape
    if n_samples >= 6 and n_feats >= 3:
        perplexity = min(5.0, float(max(2, (n_samples - 1) // 2)))
        coords = TSNE(
            n_components=2,
            perplexity=perplexity,
            init="pca",
            learning_rate="auto",
            random_state=42,
        ).fit_transform(proj_mat)
        method_name = f"t-SNE (perplexity={perplexity:.0f}, khởi tạo PCA)"
    elif n_samples >= 2 and n_feats >= 2:
        coords = PCA(n_components=2, random_state=42).fit_transform(proj_mat)
        method_name = "PCA (2 thành phần chính)"
    else:
        coords = np.zeros((n_samples, 2), dtype=float)
        method_name = "Tọa độ gốc"

    points_2d: list[EmbeddingPoint2D] = []
    for i in range(n_samples):
        txt = proj_texts[i]
        points_2d.append(
            EmbeddingPoint2D(
                label=proj_labels[i],
                category=proj_cats[i],
                preview=(txt[:135] + "…") if len(txt) > 135 else txt,
                x=round(float(coords[i, 0]), 4),
                y=round(float(coords[i, 1]), 4),
                cosine_to_title=round(float(cos_to_title[i]), 4),
            )
        )

    preproc = PreprocessingComparison(
        raw_char_count=len(full_text),
        raw_token_count=len(all_tokens),
        unique_vocab_size=len(set(all_tokens)),
        stopword_removed_count=len(removed_sw),
        retained_content_token_count=len(content_tokens),
        sample_removed_stopwords=list(dict.fromkeys(removed_sw))[:10],
        bow_matrix_shape=(int(bow_mat.shape[0]), int(bow_mat.shape[1])),
        bow_sparsity_pct=sparsity_pct,
        ngram_vocab_size=int(bon_mat.shape[1]),
    )

    return TextRepresentationReport(
        preprocessing=preproc,
        top_terms=top_terms,
        vsm_vs_dl=vsm_vs_dl,
        projection_method=method_name,
        points_2d=points_2d,
    )
