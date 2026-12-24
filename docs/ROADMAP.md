# Readifine — Kế hoạch nước rút (Không thời gian chết trong lúc chờ Train)

> **Trạng thái hiện tại (`main` @ `82be304`):**
> - **Đã hoàn thành:** Chuẩn hóa 6 bộ dữ liệu (18 file `.parquet`), 4 notebook Colab đã kiểm thử thực tế từ đầu đến cuối, Landing Page Minimal + Liquid Glass, Luồng 1 (paragraph-NLI + NER + heuristics), Luồng 2 (Gemini failover + RSS fallback + `hf_verifier.py` + cache/history), xử lý xong review vòng 1 & vòng 2, và đã có điểm Baseline (`mDeBERTa` zero-shot Macro-F1 = **0.7827** trên 1.447 mẫu; trên 200 mẫu: Gemini **0.8554** vs `mDeBERTa` **0.7910**).
> - **Đang chạy nền:** Huấn luyện fine-tune trên Google Colab GPU T4 (`02_finetune_factcheck.ipynb` → `03_finetune_reintel.ipynb`).

---

## Sơ đồ phối hợp song song (Zero Dead Time)

```mermaid
flowchart LR
    C["Colab T4 (đang chạy ngầm): NB 02 -> NB 03"] --> B_EVAL["Chặng B (Claude): Chấm sau fine-tune & điền bảng comparison.md + Slide"]
    C --> A_PLUG["Chặng B (Antigravity): Gắn model mới vào .env & ấm cache demo"]

    subgraph SPRINT["Chặng A — Làm NGAY trong lúc chờ Colab (~30-40 phút)"]
        A1["Antigravity: Module REINTEL_MODEL + 3 kịch bản Demo 1-click trên app.py"]
        B1["Claude: Mở rộng evaluate.py cho ReINTEL + Review vòng 3 + Khung Báo cáo/Slide/Q&A"]
    end

    A1 --> A_PLUG
    B1 --> B_EVAL
    A_PLUG --> DONE["Chặng C: Merge cuối, full pytest & sẵn sàng trình bày 25/12"]
    B_EVAL --> DONE
```

---

## Quyền sở hữu file (Tuyệt đối không giẫm chân nhau)

| Bên | Nhánh / Thư mục | Các file được phép tạo / sửa |
|---|---|---|
| **🤖 Antigravity** | `main` (`/Users/khgngx/Source/Readifine`) | `app.py`, `readifine/landing.py`, `readifine/demo_presets.py`, `readifine/config.py`, `readifine/logic_check/*`, `readifine/cross_check/{cache,claims,gemini_client,search,verifier}.py`, `.env.example`, `pyproject.toml`, `uv.lock`, `tests/test_reintel_and_presets.py` |
| **🧠 Claude** | `feat/claude` (`/Users/khgngx/Source/Readifine-claude`) | `scripts/evaluate.py`, `reports/*`, `docs/TECHNICAL_REPORT.md`, `docs/PRESENTATION_SLIDES.md`, `docs/QA_DEFENSE.md`, `tests/test_evaluate.py`, `tests/test_hf_verifier.py`, `readifine/cross_check/hf_verifier.py`, `readifine/schemas.py` |

---

## Chi tiết 3 chặng công việc

### Chặng A — Làm SONG SONG ngay bây giờ (trong lúc Colab đang train, ~30–40 phút)

| Mã | Ai làm | Công việc cụ thể | Đầu ra (Definition of Done) |
|---|---|---|---|
| **A-1** | **Antigravity** | Viết `readifine/logic_check/reintel.py` đọc biến `REINTEL_MODEL` từ `.env` (mặc định rỗng = bỏ qua; khi có `khgngx/visobert-reintel` tự chạy phân loại `reliable`/`unreliable` thành tín hiệu học máy thứ 5 trong `scorer.py`). | Có unit test mock pipeline, không ảnh hưởng luồng cũ khi `REINTEL_MODEL=""`. |
| **A-2** | **Antigravity** | Thêm `readifine/demo_presets.py` + thanh **Bài mẫu Demo 1-Click** trong workspace `app.py` (3 bài mẫu: *Tin thời sự chuẩn xác*, *Tin sai lệch số liệu*, *Tin giật tít thiếu nguồn*) để phòng trường hợp Wi-Fi lớp học yếu. | Chọn 1 click là nạp sẵn bài và phân tích được ngay. |
| **A-3** | **Antigravity** | Khai báo tường minh `scikit-learn` và `pyarrow` vào `dependencies` của `pyproject.toml` (theo review của Claude). | `uv sync`, `ruff check .`, `pytest -q` xanh 100%. |
| **B-1** | **Claude** | Chạy `git fetch origin && git rebase origin/main` để lấy commit mới nhất; mở rộng `scripts/evaluate.py` thêm `--task nli\|reintel` để chấm được cả model 2 nhãn ReINTEL trên `reintel_test.parquet` (429 mẫu). | `tests/test_evaluate.py` phủ cả `--task nli` và `--task reintel`, chạy xanh offline. |
| **B-2** | **Claude** | Chạy baseline nhanh hoặc kiểm tra các bản sửa vòng 2 (`d3cdfb5`, `82be304`) và ghi kết quả vào `reports/review_round3.md`. | Có `reports/review_round3.md` ngắn gọn, chỉ rõ còn/hết lỗi P0/P1. |
| **B-3** | **Claude** | Soạn sẵn bộ tài liệu bảo vệ đồ án ngày mai: `docs/TECHNICAL_REPORT.md` (báo cáo kỹ thuật NLP), `docs/PRESENTATION_SLIDES.md` (nội dung 8–10 slide), `docs/QA_DEFENSE.md` (10 câu hỏi cô giáo dễ hỏi + câu trả lời mẫu), điền sẵn mọi số liệu baseline đã có và đánh dấu `<!-- TODO_FINETUNE_METRICS -->` ở bảng kết quả sau fine-tune. | 3 file Markdown hoàn chỉnh, chặt chẽ về học thuật NLP, chỉ chờ điền 1 dòng số liệu fine-tune. |

---

### Chặng B — Ngay khi Colab train xong (~10–15 phút, tuần tự theo kết quả Colab)

| Bước | Ai làm | Công việc cụ thể |
|---|---|---|
| **1** | **Bạn** | Gửi ID model vừa được Colab đẩy lên Hugging Face Hub (ví dụ `khgngx/mdeberta-v3-vi-factcheck`, và `khgngx/visobert-reintel` nếu chạy tiếp NB 03). |
| **2** | **Claude** | Chạy `scripts/evaluate.py` với model mới trên `vifactcheck_test.parquet` (1.447 mẫu & 200 mẫu cùng tập với Gemini) → lưu `reports/finetuned_mdeberta.{json,md}`, tạo `reports/comparison.md` (Zero-shot vs Fine-tuned vs Gemini), và cập nhật con số thật vào `docs/TECHNICAL_REPORT.md` + `docs/PRESENTATION_SLIDES.md`. |
| **3** | **Antigravity** | Cập nhật `NLI_MODEL` (và `REINTEL_MODEL`) trong `.env`, chạy thử 3 kịch bản demo trên `app.py` để làm ấm cache `.cache/readifine/` cho buổi thuyết trình. |

---

### Chặng C — Chốt & Tổng duyệt (~10 phút)
1. Merge nhánh `feat/claude` vào `main`.
2. Chạy `uv run ruff check . && uv run pytest -q` kiểm tra toàn bộ dự án lần cuối.
3. Mở sẵn `http://localhost:8501` để kiểm tra Landing Page → **"Bắt đầu vào dự án"** → 3 kịch bản Demo.
