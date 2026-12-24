# Review vòng 1: code giai đoạn 1–2 của Agent A

Phạm vi: `scripts/prepare_data.py` (874a030), `notebooks/02–04` (bd4def4), parquet trong `data/processed/`.
Mức độ: **P0** sửa trước khi chạy Colab · **P1** sửa trước khi dùng kết quả/tích hợp · **P2** nên sửa.

## P0

### 1. Notebook 02, cell 5: model được nạp ở float16 trong khi bật `fp16=True`
- Checkpoint `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` lưu float16 (đã kiểm tra: `config.dtype` và tham số sau khi nạp đều là `torch.float16`, transformers 5.27.1).
- `GradScaler` của PyTorch báo `ValueError: Attempting to unscale FP16 gradients` với gradient float16, nên train rất có khả năng dừng ngay bước đầu trên Colab (chưa chạy thử trên GPU).
- Sửa: `AutoModelForSequenceClassification.from_pretrained(BASE_MODEL, dtype=torch.float32)`.

### 2. Notebook 02, cell 3: `HUB_REPO_ID = ""`
- Model chỉ lưu trên đĩa tạm của Colab; hết phiên là mất, và giai đoạn 4 không có gì để chấm.
- Sửa: đặt `HUB_REPO_ID` trước khi chạy, hoặc lưu `OUTPUT_DIR` vào Google Drive. Tương tự cho notebook 03, 04.

## P1

### 3. Notebook 04: nhãn PhoNER không khớp nơi dùng NER trong app
- Tag PhoNER: `LOCATION, PATIENT_ID, DATE, SYMPTOM_AND_DISEASE, ORGANIZATION, AGE, GENDER, NAME, TRANSPORTATION, JOB`.
- `readifine/logic_check/ner.py` chỉ đếm nhóm chứa `PER`, `ORG`, `LOC`. Gắn model mới vào thì tên người (`NAME`) luôn đếm là 0, điểm "Dẫn nguồn & thực thể" bị tụt mà không báo lỗi.
- Đây còn là dữ liệu chuyên về COVID-19, kém hợp với tin tức tổng quát. Đề xuất: giữ `NlpHUST` cho app, coi notebook 04 là thí nghiệm; nếu vẫn gắn thì ánh xạ `NAME → PER`.

### 4. `prepare_data.py:224-245`: `phoner_dev.parquet` trùng 100% với `phoner_test.parquet`
- Kiểm tra lại: 2000/2000 câu trùng. Script chỉ cảnh báo rồi vẫn ghi file, ai đọc parquet để chọn checkpoint sẽ bị rò rỉ.
- Notebook 04 đã tách dev từ train; nên làm y như vậy trong `prepare_data.py`.

### 5. ReINTEL: bài trùng nhau giữa các split
- Sau khi chuẩn hoá chữ thường/khoảng trắng: 12/437 dòng dev và 7/438 dòng test đã có trong train.
- Sửa: `drop_duplicates` trên text đã chuẩn hoá **trước** khi chia (`prepare_data.py:195-212` và notebook 03 cell 4, giữ hai nơi giống nhau).

### 6. Notebook 03: model cần văn bản đã tách từ khi suy luận
- Train dùng `underthesea.word_tokenize(format="text")`. Khi gắn vào Luồng 1 phải tách từ y hệt và thêm `underthesea` vào `pyproject.toml`, nếu không điểm sẽ lệch mà không báo lỗi.

## P2

7. **ViFactCheck train/test:** 28/1447 dòng test có `premise` xuất hiện trong train, 1 cặp trùng hoàn toàn. Nên bỏ cặp trùng khỏi train và ghi con số 28 khi báo cáo.
8. **ViWikiFC:** toàn bộ 2091 đoạn evidence của test đều có trong train (claim phần lớn khác, 9 cặp trùng). Không dùng làm bộ test độc lập; nếu bật `USE_VIWIKIFC` thì không báo cáo điểm ViWikiFC.
9. **Notebook 02 chép lại logic chuẩn hoá của `prepare_data.py`** (cell 7). Hai nơi dễ lệch nhau; khi sửa mục 7 phải sửa cả hai.
10. **Notebook 04:** phần mô tả nói có thể dùng `vinai/phobert-base-v2`, nhưng `tokenized.word_ids` chỉ có ở fast tokenizer và PhoBERT cần tách từ (PhoNER bản này ở mức âm tiết). Nên bỏ lựa chọn đó.
11. **`load_dataset` không ghim `revision`:** dữ liệu trên Hub đổi thì số liệu không tái lập được.

## Đã kiểm tra, không thấy lỗi
- Ánh xạ nhãn XNLI khớp `ClassLabel` (`entailment, neutral, contradiction`).
- Ánh xạ ViFactCheck `0/1/2`: ví dụ mẫu khớp và baseline mDeBERTa cho đường chéo trội (Macro-F1 0.78).
- Notebook 02 lấy id nhãn từ `model.config.label2id`, dùng được ngay với `scripts/evaluate.py`.
- Notebook 03 có `class_weight` cho lệch lớp; notebook 04 căn nhãn subword bằng `-100` đúng cách.
