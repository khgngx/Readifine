# So sánh trước và sau fine-tune

Nguồn: `finetune_check_report.json`, do `notebooks/05_check_finetuned_models.ipynb` (commit d0e2510) chạy trên Colab, `max_length=256`. Lần chạy này chỉ lưu Accuracy và Macro-F1.

## Fact-checking: ViFactCheck test (1447 mẫu)

| Mô hình | Accuracy | Macro-F1 |
|---|---|---|
| mDeBERTa zero-shot | 0.7740 | 0.7755 |
| mDeBERTa fine-tune | 0.8804 | 0.8806 |

Fine-tune tăng Macro-F1 10,5 điểm (0,7755 → 0,8806). Baseline ở đây (0,7755) lệch nhẹ so với `baseline_mdeberta.md` (0,7827) vì độ dài tối đa là 256 thay vì 512.

## ReINTEL test (429 mẫu)

| Mô hình | Accuracy | Macro-F1 |
|---|---|---|
| Luôn đoán lớp đa số | 0.8322 | 0.4542 |
| ViSoBERT fine-tune | 0.8811 | 0.7758 |

Dữ liệu lệch lớp nên đọc Macro-F1: Accuracy chỉ hơn baseline khoảng 5 điểm.

## Gemini (200 mẫu, seed 42)

| Mô hình | Accuracy | Macro-F1 |
|---|---|---|
| Gemini 2.5 Flash | 0.8600 | 0.8554 |
| mDeBERTa zero-shot (512) | 0.7900 | 0.7910 |

Chưa có điểm của model fine-tune trên đúng 200 mẫu này, nên **không so trực tiếp** 0,8806 với 0,8554.

## Truy xuất bằng chứng (300 đoạn, không fine-tune)

| Phương pháp | Recall@1 | MRR |
|---|---|---|
| tfidf | 0.9867 | 0.9907 |
| bge-m3 | 0.9767 | 0.9864 |
| bge-m3+reranker | 0.9633 | 0.9773 |

TF-IDF đã đạt gần tối đa, nên phép thử này không phân biệt được các phương pháp và không cho thấy bge-m3 hay reranker cải thiện.

## NER

Lần chạy này chỉ đếm số thực thể trên một câu mẫu, không đo F1, nên không có kết luận.
