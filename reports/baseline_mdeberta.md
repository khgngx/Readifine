# Đánh giá `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`

Dữ liệu: `../Readifine/data/processed/vifactcheck_test.parquet` (1447 mẫu)

- Accuracy: **0.7816**
- Macro-F1: **0.7827**

| Lớp | Precision | Recall | F1 | Số mẫu |
|---|---|---|---|---|
| supported | 0.7599 | 0.7913 | 0.7753 | 508 |
| refuted | 0.8966 | 0.7222 | 0.8000 | 468 |
| nei | 0.7227 | 0.8301 | 0.7727 | 471 |

## Ma trận nhầm lẫn (hàng = thật, cột = dự đoán)

| | supported | refuted | nei |
|---|---|---|---|
| **supported** | 402 | 22 | 84 |
| **refuted** | 64 | 338 | 66 |
| **nei** | 63 | 17 | 391 |
