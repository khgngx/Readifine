# Đánh giá `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`

Dữ liệu: `../Readifine/data/processed/vifactcheck_test.parquet` (200 mẫu)

- Accuracy: **0.7900**
- Macro-F1: **0.7910**

| Lớp | Precision | Recall | F1 | Số mẫu |
|---|---|---|---|---|
| supported | 0.7831 | 0.7927 | 0.7879 | 82 |
| refuted | 0.8800 | 0.7458 | 0.8073 | 59 |
| nei | 0.7313 | 0.8305 | 0.7778 | 59 |

## Ma trận nhầm lẫn (hàng = thật, cột = dự đoán)

| | supported | refuted | nei |
|---|---|---|---|
| **supported** | 65 | 3 | 14 |
| **refuted** | 11 | 44 | 4 |
| **nei** | 7 | 3 | 49 |
