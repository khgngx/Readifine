# Readifine — Kế hoạch triển khai

Mục tiêu: demo chạy thật + có bảng kết quả fine-tune (trước/sau) để trình bày ngày 25/12. Không bước nào phải chờ duyệt dữ liệu.

## Vai trò
| Ai | Làm gì |
|---|---|
| **Bạn** | Tài khoản/API key, chạy Colab GPU, quyết định, trình bày |
| **Agent A (Antigravity/Gemini)** | Code theo spec: scripts, notebooks, UI, test |
| **Agent B (Claude)** | Thiết kế, prompt, phương pháp đánh giá, review, slide |

## Dữ liệu (tải ngay từ Hugging Face, không cần đăng ký)
| Bộ | HF ID | Train / Dev / Test | Dùng cho |
|---|---|---|---|
| ViFactCheck | `tranthaihoa/vifactcheck` | 5.062 / 723 / 1.447 | Kiểm chứng claim↔evidence + **bộ test chính** (MIT) |
| ViNLI | `presencesw/vinli_4_label` | 24.376 / 3.009 / 2.991 | Fine-tune NLI (lọc nhãn "other") |
| XNLI-vi | `facebook/xnli` (config `vi`) | 392k / 2.490 / 5.010 | Bổ sung NLI (lấy mẫu con) |
| ViWikiFC | `High-Will/ViWikiFC` | 16.738 / 2.090 / 2.091 | Kiểm chứng (Wikipedia) |
| ReINTEL | `ReliableAI/ReINTEL` | 4.372 / 3.288 | Phân loại tin đáng tin (Luồng 1) — bản sao, chỉ học thuật; kiểm tra test có nhãn |
| PhoNER_COVID19 | `hungphongtrn/PhoNer_Covid19` | 5.027 / 2.000 / 2.000 | NER (tùy chọn) |

## Sơ đồ phụ thuộc
```mermaid
flowchart TD
    S0["Bước 0: Chuẩn bị - Bạn"] --> A["Nhánh A: Dữ liệu"]
    S0 --> C["Nhánh C: Sản phẩm"]
    S0 --> E["Nhánh E: Slide"]
    A --> B1["B1: Fine-tune ViFactCheck + ViNLI"]
    A --> D1["D1: Đánh giá baseline zero-shot"]
    B1 --> B2["B2: Fine-tune ReINTEL"]
    B2 --> B3["B3: Fine-tune NER - tùy chọn"]
    B1 --> D2["D2: Đánh giá sau fine-tune"]
    D1 --> D2
    B1 --> C2["C2: Gắn model fine-tune vào app"]
    C --> C2
    D2 --> E2["E2: Chèn số liệu vào slide"]
    E --> E2
    C2 --> DEMO["Demo 25/12"]
    E2 --> DEMO
```

## Phần TUẦN TỰ (bắt buộc theo thứ tự)
| # | Việc | Ai | Điều kiện xong |
|---|---|---|---|
| 0.1 | Điền `GEMINI_API_KEY` vào `.env` | Bạn | App chạy Luồng 2 không báo thiếu key |
| 0.2 | Tạo HF token quyền *write* (huggingface.co/settings/tokens) | Bạn | `huggingface-cli login` thành công |
| 0.3 | `git push origin main`, mở Colab chọn GPU T4 | Bạn | Link "Open in Colab" mở được notebook |
| 1 | Nhánh A: tải + chuẩn hóa dữ liệu | Agent A | `data/processed/*.parquet` + bảng phân bố nhãn |
| 2 | B1: fine-tune ViFactCheck + ViNLI (Colab) | Agent A viết, Bạn chạy | Model trên `khgngx/...`, Macro-F1 test |
| 3 | D2: đánh giá sau fine-tune | Agent A | Bảng trước/sau |
| 4 | C2: đổi `NLI_MODEL` sang model fine-tune, chạy lại app | Agent A | App dùng model mới |
| 5 | E2: chèn số liệu vào slide, tổng duyệt | Agent B + Bạn | Slide hoàn chỉnh |

GPU Colab miễn phí chỉ 1 phiên ⇒ B1 → B2 → B3 phải chạy **lần lượt**.

## Phần SONG SONG (chạy cùng lúc ngay sau Bước 0)
| Nhánh | Việc | Ai | File (không đụng nhau) | Thời gian |
|---|---|---|---|---|
| **A – Dữ liệu** | `scripts/prepare_data.py`: tải 6 bộ, chuẩn hóa `{premise, hypothesis, label}` 3 nhãn `supported/refuted/nei`; kiểm tra mapping nhãn; `data/README.md` | Agent A | `scripts/`, `data/` | ~1 giờ |
| **C – Sản phẩm** | Chạy Luồng 2 với 3–5 bài VnExpress thật, tinh chỉnh prompt; viết `hf_verifier.py` (bge-m3 + reranker + NLI) chạy song song Gemini | Agent B thiết kế/prompt, Agent A code | `readifine/cross_check/` | ~2 giờ |
| **D1 – Baseline** | `scripts/evaluate.py` trên test ViFactCheck: Accuracy, Macro-F1, ma trận nhầm lẫn cho zero-shot mDeBERTa và Gemini (mẫu ~200 câu) | Agent B thiết kế, Agent A code | `scripts/evaluate.py`, `reports/` | ~1 giờ (sau A) |
| **E – Slide** | `docs/presentation.md` 8 slide: vấn đề → Automated Fact-Checking (FEVER) → kiến trúc 2 luồng → Luồng 1 → Luồng 2 (RAG) → model & Transformer → dữ liệu & đánh giá → hạn chế & hướng phát triển | Agent B | `docs/` | ~1 giờ |
| **B – Notebooks** | `02_finetune_factcheck.ipynb`, `03_finetune_reintel.ipynb` (PhoBERT, tách từ), `04_finetune_ner.ipynb` — viết song song với A, chạy tuần tự trên Colab | Agent A viết, Bạn chạy | `notebooks/` | viết ~1 giờ; chạy ~1,5 / 0,5 / 0,5 giờ |

## Lịch dự kiến (tính từ lúc bắt đầu)
| Mốc | Kết quả |
|---|---|
| +1 giờ | Dữ liệu sạch, notebook 02 sẵn sàng, slide nháp |
| +2 giờ | Baseline zero-shot + Gemini; Luồng 2 chạy bài thật |
| +3,5 giờ | Model fine-tune đầu tiên trên Hub; bảng trước/sau |
| Tối nay | ReINTEL fine-tune xong; app dùng model mới; slide hoàn chỉnh |
| 25/12 | Trình bày |

## Quy tắc làm song song
1. Mỗi nhánh một git branch: `feat/a-data`, `feat/b-notebooks`, `feat/c-product`, `feat/d-eval`, `docs/e-slides`; Bạn merge.
2. `readifine/schemas.py` là hợp đồng chung — chỉ Agent B sửa.
3. Mỗi agent chỉ sửa file trong cột "File" của nhánh mình.
4. Agent B review trước khi merge.

## Sau buổi trình bày (tùy chọn)
- Deploy HF Spaces (Docker); chuyển Next.js + FastAPI.
- Thêm kiểm tra tự mâu thuẫn trong bài (NLI giữa các câu).
- Báo cáo cuối: phương pháp, kết quả, hạn chế.
