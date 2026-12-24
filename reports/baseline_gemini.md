# Đánh giá `gemini-2.5-flash`

Dữ liệu: `../Readifine/data/processed/vifactcheck_test.parquet` (200 mẫu)

- Accuracy: **0.8600**
- Macro-F1: **0.8554**

| Lớp | Precision | Recall | F1 | Số mẫu |
|---|---|---|---|---|
| supported | 0.8889 | 0.8780 | 0.8834 | 82 |
| refuted | 0.7808 | 0.9661 | 0.8636 | 59 |
| nei | 0.9348 | 0.7288 | 0.8190 | 59 |

## Ma trận nhầm lẫn (hàng = thật, cột = dự đoán)

| | supported | refuted | nei |
|---|---|---|---|
| **supported** | 72 | 7 | 3 |
| **refuted** | 2 | 57 | 0 |
| **nei** | 7 | 9 | 43 |
