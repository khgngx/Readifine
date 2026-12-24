# Readifine

Công cụ hỗ trợ kiểm tra **dấu hiệu tin cậy nội tại** và **đối chiếu nguồn bên ngoài** cho các bài báo tiếng Việt (bản MVP dùng Streamlit + Hugging Face + Gemini).

> **Lưu ý:** Readifine đưa ra *Điểm tín hiệu tin cậy* kèm giải thích theo từng tiêu chí, không khẳng định tuyệt đối "% thật / giả".

## Kiến trúc 2 luồng

1. **Luồng 1 – Kiểm tra logic (Hugging Face + heuristics, chạy local):**
   - Tính nhất quán tiêu đề ↔ nội dung (NLI: `mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`)
   - Dẫn nguồn & thực thể nêu trong bài (NER: `NlpHUST/ner-vietnamese-electra-base` + regex cụm dẫn nguồn)
   - Ngôn ngữ giật tít / cảm xúc mạnh (từ điển heuristics tiếng Việt)
   - Mức độ cụ thể về số liệu & ngày tháng (regex)
2. **Luồng 2 – Đối chiếu nguồn (Gemini API + Google Search Grounding):**
   - Trích 5–8 nhận định chính (structured output)
   - Tìm tối đa 5 bài báo liên quan từ các nguồn uy tín tiếng Việt (Google Search Grounding)
   - Đối chiếu từng nhận định: `supported` (✅) / `contradicted` (❌) / `not_mentioned` (➖) kèm trích dẫn & link nguồn

## Cài đặt & chạy

Yêu cầu: đã cài [`uv`](https://docs.astral.sh/uv/) và Python 3.12.

```bash
# 1. Cài đặt môi trường & thư viện
uv sync

# 2. Tạo file .env và điền GEMINI_API_KEY (lấy tại https://aistudio.google.com/apikey)
cp .env.example .env

# 3. (Tuỳ chọn) Tải trước model Hugging Face (~1 GB) vào cache local
uv run python scripts/download_models.py

# 4. Chạy ứng dụng Streamlit
uv run streamlit run app.py
```

## Kiểm thử & lint

```bash
uv run pytest -q
uv run ruff check .
```

## Notebook pipeline (Colab / Jupyter)

Notebook [`notebooks/01_pipeline_demo.ipynb`](notebooks/01_pipeline_demo.ipynb) nối 5 model mã nguồn mở từ Hugging Face thành một pipeline hoàn chỉnh (chạy được trên Colab GPU T4 miễn phí, ~4 GB VRAM) và có cell hướng dẫn xem trực tiếp kiến trúc / mã nguồn Python / `config.json` của từng model.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/khgngx/Readifine/blob/main/notebooks/01_pipeline_demo.ipynb)
*(Link Colab hoạt động sau khi bạn `git push` lên GitHub.)*

| # | Vai trò | Model Hugging Face | Kiến trúc |
|---|---|---|---|
| 1 | Tóm tắt bài, rút ý chính | `VietAI/vit5-base-vietnews-summarization` | T5 |
| 2 | Nhận diện thực thể (PER/ORG/LOC) | `NlpHUST/ner-vietnamese-electra-base` | ELECTRA |
| 3 | Embedding tìm bằng chứng liên quan | `BAAI/bge-m3` | XLM-RoBERTa |
| 4 | Kiểm tra logic (NLI) | `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` | DeBERTa-v3 |
| 5 | Rerank độ liên quan của bằng chứng | `BAAI/bge-reranker-v2-m3` | XLM-RoBERTa |

Các notebook fine-tune trên Google Colab T4 (tự tải dữ liệu trực tiếp từ HF, không cần upload file local):
- [`notebooks/02_finetune_factcheck.ipynb`](notebooks/02_finetune_factcheck.ipynb) — fine-tune `mDeBERTa-v3-base-xnli` trên ViFactCheck + ViNLI ([Open in Colab](https://colab.research.google.com/github/khgngx/Readifine/blob/main/notebooks/02_finetune_factcheck.ipynb))
- [`notebooks/03_finetune_reintel.ipynb`](notebooks/03_finetune_reintel.ipynb) — fine-tune `vinai/phobert-base-v2` trên ReINTEL, có tách từ & `class_weight` ([Open in Colab](https://colab.research.google.com/github/khgngx/Readifine/blob/main/notebooks/03_finetune_reintel.ipynb))
- [`notebooks/04_finetune_ner.ipynb`](notebooks/04_finetune_ner.ipynb) — fine-tune NER trên PhoNER_COVID19, tách `dev` sạch từ `train` ([Open in Colab](https://colab.research.google.com/github/khgngx/Readifine/blob/main/notebooks/04_finetune_ner.ipynb))

## Cấu trúc thư mục

```text
Readifine/
├── app.py                        # Giao diện Streamlit
├── notebooks/
│   └── 01_pipeline_demo.ipynb    # Demo nối 5 model Hugging Face + xem code model
├── readifine/
│   ├── config.py                 # Đọc biến môi trường (.env)
│   ├── schemas.py                # Pydantic schemas
│   ├── extractor.py              # Trích bài từ URL / văn bản thuần (trafilatura)
│   ├── logic_check/              # Luồng 1: NLI, NER, heuristics, tổng hợp điểm
│   └── cross_check/              # Luồng 2: Gemini client, claims, search, verifier
├── scripts/
│   └── download_models.py        # Tải trước model HF về cache
└── tests/                        # Unit test không cần mạng / API key
```

## Kế hoạch phát triển

Xem chi tiết các bước tuần tự, các nhánh song song, dữ liệu fine-tune và phân vai trong [`docs/ROADMAP.md`](docs/ROADMAP.md).

## Lưu ý đạo đức & kỹ thuật

- Tôn trọng `robots.txt` và điều khoản sử dụng của từng trang báo; chỉ lưu/hiển thị trích đoạn ngắn kèm link về bài gốc.
- Các phần cải tiến tiếp theo (fine-tune PhoBERT trên ReINTEL, cache/DB, Next.js + FastAPI) được đánh dấu `# TODO:` trong mã nguồn.
