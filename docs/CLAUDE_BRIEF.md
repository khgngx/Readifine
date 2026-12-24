# Brief giao việc cho Claude (Agent B) — Chặng nước rút trong lúc chờ Colab Train

Bạn là **Agent B (Claude)** làm việc trong worktree `/Users/khgngx/Source/Readifine-claude` (nhánh `feat/claude`), phối hợp song song với **Agent A (Antigravity)** trên nhánh `main` để tận dụng 100% thời gian trong lúc Google Colab đang fine-tune model.

## 1. Bước đầu tiên bắt buộc: Đồng bộ code mới nhất từ `origin/main`
Trước khi sửa bất kỳ file nào, hãy chạy:
```bash
git fetch origin && git rebase origin/main
uv run pytest -q
```
*(Agent A đã đẩy lên `origin/main` các bản sửa cho `review_round1.md` & `review_round2.md`, nâng cấp paragraph-NLI ở `readifine/logic_check/nli.py`, đổi notebook 03 sang `uitnlp/visobert` không bị gated, và thêm Landing Page tại `readifine/landing.py`.)*

## 2. Quyền sở hữu file (KHÔNG sửa file của Agent A để tránh conflict)
- **File bạn được tạo / sửa trong chặng này:**
  - `scripts/evaluate.py`
  - `tests/test_evaluate.py`
  - `tests/test_hf_verifier.py`
  - `readifine/cross_check/hf_verifier.py` *(nếu cần tối ưu thêm)*
  - `reports/*` (`reports/review_round3.md`, `reports/comparison.md`, `reports/finetuned_*`, `reports/README.md`)
  - `docs/TECHNICAL_REPORT.md`
  - `docs/PRESENTATION_SLIDES.md`
  - `docs/QA_DEFENSE.md`
- **File của Agent A (chỉ đọc để review, KHÔNG sửa):** `app.py`, `pyproject.toml`, `.env.example`, `readifine/landing.py`, `readifine/demo_presets.py`, `readifine/config.py`, `readifine/logic_check/*`, `readifine/cross_check/{cache,claims,gemini_client,search,verifier}.py`, `notebooks/*`.

---

## 3. Ba nhiệm vụ làm NGAY BÂY GIỜ (Chặng A — không cần đợi Colab)

### Nhiệm vụ B-1: Mở rộng `scripts/evaluate.py` hỗ trợ thêm ReINTEL (`--task nli|reintel`)
- Giữ tương thích ngược 100% với CLI hiện tại (`--task nli` là mặc định).
- Khi `--task reintel`:
  - Đọc parquet theo Data Contract ReINTEL (`../Readifine/data/processed/reintel_test.parquet`, cột `text: str`, `label: int` với `0 = reliable`, `1 = unreliable`).
  - Với model HF 2 nhãn (ví dụ `khgngx/visobert-reintel`, `id2label = {0: "reliable", 1: "unreliable"}`): ánh xạ nhãn qua `id2label` (`unreliable`/`1`/`fake` → `1`, `reliable`/`0`/`real` → `0`), chạy batch `truncation=True, max_length=256`.
  - Xuất JSON + Markdown gồm: `Accuracy`, `Macro-F1`, `Precision/Recall/F1` từng lớp (`reliable`, `unreliable`) và confusion matrix `2×2`.
- Bổ sung unit test offline (mock pipeline, không gọi mạng) vào `tests/test_evaluate.py`.

### Nhiệm vụ B-2: Review vòng 3 (`reports/review_round3.md`)
- Kiểm tra nhanh các commit mới trên `main` (`e3bf973` → `82be304`):
  - Các lỗi P0/P1 nêu ở `reports/review_round2.md` (`hashlib_key`, `hf_sig`, ghép cặp verdict theo claim, loại bài gốc, tách đoạn NLI ở `readifine/logic_check/nli.py`, chống crash Colab ở `notebooks/01–04`) đã được xử lý triệt để chưa.
- Ghi kết quả ngắn gọn, rõ mức độ ưu tiên (nếu còn) vào `reports/review_round3.md`.

### Nhiệm vụ B-3: Soạn sẵn bộ tài liệu Học thuật & Trình bày (`docs/`)
Viết bằng **tiếng Việt rõ ràng, chuẩn thuật ngữ NLP**, bám sát đúng kiến trúc & code thực tế của repo:
1. **`docs/TECHNICAL_REPORT.md` — Báo cáo kỹ thuật dự án Readifine:**
   - Phát biểu bài toán *Automated Fact-Checking* cho tin tức tiếng Việt (tham chiếu hướng tiếp cận FEVER: Claim Extraction → Evidence Retrieval → Claim Verification).
   - Kiến trúc 2 luồng của Readifine & ánh xạ từng module sang bài toán NLP + họ kiến trúc Transformer (Encoder-only: `mDeBERTa-v3`, `ELECTRA NER`, `bge-m3` Bi-encoder, `bge-reranker-v2-m3` Cross-encoder, `ViSoBERT`; Encoder–Decoder: `ViT5`; Decoder-only + Grounding/RAG: `Gemini`).
   - Quy trình chuẩn hóa & khử rò rỉ dữ liệu trên 6 bộ dữ liệu tiếng Việt (`ViFactCheck`, `ViNLI`, `ViWikiFC`, `XNLI-vi`, `ReINTEL`, `PhoNER_COVID19` — nêu rõ các phát hiện thực nghiệm như `ReINTEL` test không nhãn, khử 88 bài trùng, `PhoNER` validation trùng test).
   - Kết quả thực nghiệm: điền sẵn đầy đủ bảng Baseline đã chạy thật trong `reports/` (`mDeBERTa` zero-shot trên 1.447 mẫu ViFactCheck test: Accuracy `0.7816`, Macro-F1 `0.7827`; so sánh cùng 200 mẫu: Gemini `0.8554` vs `mDeBERTa` `0.7910`), và chừa dòng `<!-- TODO_FINETUNE_METRICS -->` sẵn sàng điền điểm sau fine-tune.
   - Thảo luận hạn chế & hướng phát triển (vì sao dùng *"Điểm tín hiệu tin cậy"* thay vì hứa hẹn *"% thật/giả"*).
2. **`docs/PRESENTATION_SLIDES.md` — Nội dung chi tiết 9–10 slide thuyết trình:**
   - Chia từng Slide (`## Slide 1: ...` → bullet ngắn gọn chiếu trên màn hình + mục `**Lời dẫn thuyết trình (Speaker notes):**` 3–4 câu tự nhiên để người dùng đọc/nói trước giảng viên).
   - Cũng đánh dấu `<!-- TODO_FINETUNE_METRICS -->` tại slide Thực nghiệm.
3. **`docs/QA_DEFENSE.md` — 10 câu hỏi phản biện giảng viên NLP dễ hỏi nhất & câu trả lời mẫu:**
   - Ví dụ: *"Tại sao không chỉ gọi mỗi Gemini API mà cần pipeline Hugging Face?"*, *"Tại sao không kết luận bài báo 85% là thật?"*, *"Bi-encoder (`bge-m3`) và Cross-encoder (`bge-reranker-v2-m3`) khác nhau thế nào?"*, *"Xử lý đặc thù tiếng Việt và rò rỉ dữ liệu ra sao?"*, *"Tại sao đoạn văn dài làm giảm điểm NLI và nhóm đã xử lý thế nào?"*...

---

## 4. Nhiệm vụ ngay khi người dùng báo Colab đã train xong (Chặng B)
Khi người dùng gửi repo ID model đã fine-tune (ví dụ `khgngx/mdeberta-v3-vi-factcheck` và/hoặc `khgngx/visobert-reintel`):
1. Chạy `scripts/evaluate.py` trên:
   - Toàn bộ `../Readifine/data/processed/vifactcheck_test.parquet` (1.447 mẫu) → `reports/finetuned_mdeberta.json` & `.md`.
   - Cùng tập 200 mẫu (`--limit 200`) → `reports/finetuned_mdeberta_n200.json` & `.md`.
   - *(Nếu có model ReINTEL)* `../Readifine/data/processed/reintel_test.parquet` (`--task reintel`) → `reports/finetuned_reintel.json` & `.md`.
2. Tổng hợp bảng so sánh **Trước fine-tune vs Sau fine-tune vs Gemini** vào `reports/comparison.md` và cập nhật `reports/README.md`.
3. Thay thế `<!-- TODO_FINETUNE_METRICS -->` trong `docs/TECHNICAL_REPORT.md` và `docs/PRESENTATION_SLIDES.md` bằng số liệu thật + nhận xét ngắn về mức cải thiện.

## 5. Kiểm tra trước khi báo hoàn thành mỗi chặng
```bash
uv run ruff check .
uv run pytest -q
```
Commit gọn trên nhánh `feat/claude` và báo lại danh sách file + kết quả kiểm thử cho người dùng.
