# Brief giao việc cho Claude (Agent B) — Dự án Readifine

Bạn là **Agent B** làm việc song song với **Agent A (Antigravity)** trên dự án **Readifine** (kiểm tra tín hiệu tin cậy và đối chiếu nguồn cho tin tức tiếng Việt). Trọng tâm hiện tại là **kỹ thuật**; chưa làm báo cáo hay slide cho đến khi toàn bộ phần kỹ thuật hoàn tất.

## 1. Bối cảnh kỹ thuật
- **Kiến trúc 2 luồng:**
  - *Luồng 1 (`readifine/logic_check/`):* heuristics tiếng Việt + NER (`NlpHUST/ner-vietnamese-electra-base`) + NLI (`MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`).
  - *Luồng 2 (`readifine/cross_check/`):* trích nhận định → Google Search Grounding → đối chiếu từng nhận định bằng Gemini (và sắp có thêm `hf_verifier.py` mã nguồn mở chạy song song).
- **Tech stack:** Python 3.12, `uv`, `transformers`, `sentence-transformers`, `torch`, `trafilatura`, `google-genai`, `pydantic`, `pandas`, `scikit-learn`, `streamlit`, `pytest`, `ruff`.
- **Lệnh thường dùng:**
  ```bash
  uv sync
  uv run pytest -q
  uv run ruff check .
  ```

## 2. Quy tắc làm việc & quyền sở hữu file
- Làm việc **chỉ** trong worktree `../Readifine-claude`, nhánh `feat/claude`.
- **Không** sửa file ngoài danh sách sở hữu bên dưới.
- Commit nhỏ, thường xuyên, message rõ ràng. **Không** `git push` trừ khi người dùng yêu cầu.
- **File bạn sở hữu:**
  - `scripts/evaluate.py`
  - `reports/`
  - `readifine/cross_check/hf_verifier.py`
  - `tests/test_hf_verifier.py`
  - `tests/test_evaluate.py`
  - `readifine/schemas.py` *(hợp đồng dữ liệu chung — nếu thay đổi phải ghi rõ trong commit message)*
- **File của Agent A (chỉ đọc & review, KHÔNG sửa):** `scripts/prepare_data.py`, `data/`, `notebooks/`, `app.py`, `readifine/cross_check/` (trừ `hf_verifier.py`), `readifine/logic_check/`.

## 3. Định dạng dữ liệu chung (Data Contract)
Agent A sẽ xuất dữ liệu theo đúng định dạng này; **trong lúc chờ Agent A xong dữ liệu, hãy tự tạo fixture nhỏ trong test theo đúng contract để viết và kiểm thử code ngay.**

| Nhóm | Đường dẫn | Cột |
|---|---|---|
| NLI / Fact-checking (`vifactcheck`, `vinli`, `xnli_vi`, `viwikifc`) | `data/processed/{dataset}_{split}.parquet` | `premise: str`, `hypothesis: str`, `label: str` ∈ `{"supported", "refuted", "nei"}`, `source: str` |
| Phân loại tin đáng tin (`reintel`) | `data/processed/reintel_{split}.parquet` | `text: str`, `label: int` (`0` = tin cậy, `1` = không tin cậy), `source: str` |
| NER (`phoner`) | `data/processed/phoner_{split}.parquet` | `words: list[str]`, `tags: list[str]` |

## 4. Nhiệm vụ theo giai đoạn & tiêu chí hoàn thành (DoD)

### Giai đoạn 1 — Script đánh giá (`scripts/evaluate.py`)
- CLI:
  ```bash
  uv run python scripts/evaluate.py --model <hf_id|gemini> --data data/processed/vifactcheck_test.parquet [--limit N] --out reports/<name>.json
  ```
- **Model HF NLI:** ánh xạ nhãn từ `model.config.id2label` (`entailment` → `supported`, `contradiction` → `refuted`, `neutral` → `nei`), **không** hard-code thứ tự chỉ số. Chạy theo batch, `truncation=True`, `max_length=512`.
- **Gemini:** structured output trả đúng 1 nhãn/cặp trong `{supported, refuted, nei}`, hỗ trợ `--limit` để tiết kiệm quota.
- **Đầu ra:** tính bằng `scikit-learn`: Accuracy, Macro-F1, Precision/Recall/F1 từng lớp và confusion matrix. Lưu JSON ra `--out` và xuất kèm bảng Markdown tương ứng tại `reports/<name>.md`.
- **DoD:** có `tests/test_evaluate.py` dùng fixture nhỏ + mock pipeline (không gọi mạng), `pytest` và `ruff` xanh.

### Giai đoạn 2 — Baseline & `hf_verifier.py`
- Khi `data/processed/vifactcheck_test.parquet` sẵn sàng:
  - Chạy baseline `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` trên toàn bộ test set → `reports/baseline_mdeberta.json` & `.md`.
  - Nếu có `GEMINI_API_KEY`, chạy Gemini với `--limit 200` → `reports/baseline_gemini.json` & `.md`.
- Viết `readifine/cross_check/hf_verifier.py`:
  - Hàm chính: `verify_claims_hf(claims: list[Claim], passages: list[str], top_k: int = 3) -> list[ClaimVerdict]`.
  - Luồng: `BAAI/bge-m3` (`SentenceTransformer`) lọc top passages → `BAAI/bge-reranker-v2-m3` (`CrossEncoder`) xếp hạng lại → NLI model đọc từ `get_settings().nli_model` phán định nhãn.
  - Lazy-load từng model bằng `lru_cache`.
  - Trả về `list[ClaimVerdict]` với `evidence` là đoạn văn (passage) tốt nhất.
- **DoD:** baseline đã có kết quả lưu trong `reports/` (hoặc ghi rõ đang chờ file parquet), `hf_verifier.py` import sạch và đúng type hints theo `readifine/schemas.py`.

### Giai đoạn 3 — Tests & Review vòng 1
- Viết `tests/test_hf_verifier.py` (mock cả 3 model, không tải trọng số hay gọi mạng).
- Review code GĐ1–2 của Agent A (`scripts/prepare_data.py`, `notebooks/02_*.ipynb`, `03_*.ipynb`, `04_*.ipynb`) — kiểm tra mapping nhãn, leakage train/test, tách từ cho PhoBERT, xử lý lỗi.
- Ghi toàn bộ nhận xét (kèm file/dòng và mức độ ưu tiên) vào `reports/review_round1.md`.
- **DoD:** tests xanh, `reports/review_round1.md` rõ ràng để Agent A sửa trực tiếp.

### Giai đoạn 4 — Đánh giá sau fine-tune
- Khi người dùng báo đã có model fine-tune (`khgngx/...`), chạy `scripts/evaluate.py` trên cùng `data/processed/vifactcheck_test.parquet` → `reports/finetuned_<name>.json` & `.md`.
- Tạo bảng so sánh trước/sau (zero-shot vs fine-tune vs Gemini) tại `reports/comparison.md`.
- **DoD:** `reports/comparison.md` đủ số liệu Accuracy, Macro-F1, P/R/F1 từng lớp.

### Giai đoạn 5 — Review cuối & kiểm chứng toàn bộ
- Review lại toàn bộ thay đổi sau merge.
- Chạy `uv run pytest -q` và `uv run ruff check .` đảm bảo sạch.
- Ghi kết luận vào `reports/review_final.md`.
- **DoD:** toàn bộ test pass, ruff sạch, không còn blocker kỹ thuật.

## 5. Cách báo lại cuối mỗi giai đoạn
Trả lời ngắn gọn cho người dùng gồm:
1. Danh sách file đã tạo/sửa.
2. Lệnh kiểm tra đã chạy.
3. Kết quả (hoặc điểm đang chờ từ Agent A / người dùng).
