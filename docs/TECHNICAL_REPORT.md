# Readifine — Báo cáo kỹ thuật

Công cụ hỗ trợ đánh giá tín hiệu tin cậy và đối chiếu nguồn cho tin tức tiếng Việt.

## 1. Bài toán

*Automated Fact-Checking* (kiểm chứng tự động) thường được chia thành ba bước, theo hướng của bộ dữ liệu FEVER (Thorne và cộng sự, 2018):

1. **Claim extraction:** rút các nhận định kiểm chứng được khỏi văn bản.
2. **Evidence retrieval:** tìm đoạn bằng chứng liên quan.
3. **Claim verification:** phân loại quan hệ giữa bằng chứng và nhận định: *supported*, *refuted* hoặc *not enough information (NEI)*.

Bước 3 là bài toán **Natural Language Inference (NLI)**: cho tiền đề (bằng chứng) và giả thuyết (nhận định), dự đoán *entailment*, *contradiction* hoặc *neutral*.

Tiếng Việt có thêm khó khăn: ít dữ liệu gán nhãn hơn tiếng Anh, và một số mô hình (PhoBERT) cần tách từ trước khi mã hoá.

## 2. Kiến trúc hệ thống

```text
URL / văn bản ──► trích bài (trafilatura)
                    ├─► Luồng 1: tín hiệu nội tại ──► Điểm tín hiệu tin cậy
                    └─► Luồng 2: claim ──► tìm nguồn ──► kiểm chứng
```

### 2.1 Luồng 1: tín hiệu nội tại

| Tín hiệu | Cách làm | Trọng số |
|---|---|---|
| Nhất quán tiêu đề ↔ nội dung | NLI trên nhiều đoạn ngắn của thân bài (tiền đề) và tiêu đề (giả thuyết) | 0,35 |
| Dẫn nguồn và thực thể | NER (người, tổ chức, địa điểm) kết hợp regex cụm dẫn nguồn, trên 2.000 ký tự đầu | 0,30 |
| Ngôn ngữ trung tính | Từ điển cụm giật tít, dấu cảm thán, từ viết hoa | 0,20 |
| Số liệu và mốc thời gian | Regex | 0,15 |
| Phân loại ReINTEL (tuỳ chọn, mặc định tắt) | ViSoBERT fine-tune, bật bằng `REINTEL_MODEL` | 0,30 |

Điểm cuối là trung bình có trọng số của các tín hiệu chạy được. Tín hiệu bị lỗi được bỏ qua và báo trên giao diện.

### 2.2 Luồng 2: đối chiếu nguồn

1. Gemini rút tối đa 6 nhận định (structured output).
2. Tìm nguồn bằng Gemini với Google Search Grounding; khi lỗi thì chuyển sang RSS của Bing và Google News.
3. Hai bộ kiểm chứng chạy song song:
   - **Gemini:** đánh giá từng nhận định dựa trên nguồn tìm được; URL không có trong danh sách nguồn bị loại.
   - **Mã nguồn mở** (`hf_verifier.py`): `bge-m3` giữ 12 đoạn gần nhất → `bge-reranker-v2-m3` chọn 3 đoạn → NLI. Nhãn mạnh nhất thắng; dưới ngưỡng 0,5 thì kết luận *không đề cập*.

### 2.3 Ánh xạ mô hình

| Mô hình | Bài toán NLP | Họ kiến trúc | Vai trò trong dự án |
|---|---|---|---|
| `mDeBERTa-v3-base-xnli` | NLI đa ngôn ngữ | Encoder-only | Luồng 1 (tiêu đề), Luồng 2 (kiểm chứng) |
| `NlpHUST/ner-vietnamese-electra-base` | Nhận dạng thực thể | Encoder-only (ELECTRA) | Luồng 1 |
| `BAAI/bge-m3` | Truy xuất ngữ nghĩa | Encoder, **bi-encoder** | Luồng 2 |
| `BAAI/bge-reranker-v2-m3` | Xếp hạng lại | Encoder, **cross-encoder** | Luồng 2 |
| `uitnlp/visobert` | Phân loại tin đáng tin | Encoder-only | Huấn luyện ở notebook 03; tín hiệu **tuỳ chọn** ở Luồng 1 (`REINTEL_MODEL`, mặc định tắt) |
| `VietAI/vit5-base-vietnews-summarization` | Tóm tắt | Encoder–decoder (T5) | Chỉ trong notebook 01 |
| Gemini | Rút claim, tìm nguồn, kiểm chứng | Mô hình sinh (LLM) có grounding | Luồng 2 |

## 3. Dữ liệu

| Bộ | Train / Dev / Test sau chuẩn hoá | Dùng cho |
|---|---|---|
| ViFactCheck | 5.061 / 723 / 1.447 | Kiểm chứng, **bộ test chính** |
| ViNLI | 18.282 / 2.255 / 2.264 | Huấn luyện NLI |
| XNLI-vi | 15.000 / 2.490 / 5.010 | Đã chuẩn hoá, chưa dùng để huấn luyện |
| ViWikiFC | 16.738 / 2.090 / 2.091 | Đã chuẩn hoá, mặc định không dùng |
| ReINTEL | 3.426 / 428 / 429 | Phân loại tin đáng tin |
| PhoNER_COVID19 | 4.524 / 503 / 2.000 | NER (thí nghiệm) |

Tất cả được đưa về một định dạng chung (`premise, hypothesis, label` cho NLI).

**Các vấn đề dữ liệu phát hiện được và cách xử lý**

- ReINTEL: tập test chính thức không có nhãn, nên chia lại tập train theo tỉ lệ 80/10/10 (stratified, seed 42); khử 88 bài trùng trước khi chia.
- ReINTEL lệch lớp khoảng 83/17, nên dùng trọng số lớp khi huấn luyện.
- PhoNER: bản trên Hugging Face có validation trùng 100% với test, nên tách dev từ train.
- ViFactCheck: bỏ khỏi train 1 cặp trùng hoàn toàn với test. Vẫn còn một số đoạn bằng chứng của test xuất hiện trong train (28/1.447 dòng ở bản đầu).
- ViNLI: bỏ nhãn `other`.

## 4. Huấn luyện

Theo `notebooks/02_finetune_factcheck.ipynb`: fine-tune `mDeBERTa-v3-base-xnli` trên ViFactCheck train và ViNLI train, chọn checkpoint theo Macro-F1 trên ViFactCheck dev. Độ dài tối đa 256, 2 epoch, batch 8 × tích luỹ gradient 2, learning rate 2e-5, chạy trên GPU T4 của Colab.

## 5. Thực nghiệm

Độ đo: Accuracy, Macro-F1, Precision/Recall/F1 từng lớp, ma trận nhầm lẫn. Script: `scripts/evaluate.py`; kết quả trong `reports/`.

**Trước fine-tune, toàn bộ ViFactCheck test (1.447 mẫu)**

| Mô hình | Accuracy | Macro-F1 |
|---|---|---|
| mDeBERTa zero-shot | 0,7816 | 0,7827 |

**Trên cùng 200 mẫu (seed 42)**

| Mô hình | Accuracy | Macro-F1 |
|---|---|---|
| Gemini 2.5 Flash | 0,8600 | 0,8554 |
| mDeBERTa zero-shot | 0,7900 | 0,7910 |

**Sau fine-tune**

Đo trên Colab bằng notebook 05, độ dài tối đa 256 cho cả hai mô hình (vì vậy baseline lệch nhẹ so với bảng trên).

| Bài toán | Mô hình | Accuracy | Macro-F1 |
|---|---|---|---|
| ViFactCheck test (1.447) | mDeBERTa zero-shot | 0,7740 | 0,7755 |
| ViFactCheck test (1.447) | mDeBERTa **fine-tune** | 0,8804 | **0,8806** |
| ReINTEL test (429) | Luôn đoán lớp đa số | 0,8322 | 0,4542 |
| ReINTEL test (429) | ViSoBERT **fine-tune** | 0,8811 | **0,7758** |

Fine-tune tăng Macro-F1 kiểm chứng 10,5 điểm. Với ReINTEL, Accuracy chỉ hơn baseline khoảng 5 điểm nhưng Macro-F1 cao hơn nhiều, nghĩa là mô hình nhận ra được lớp thiểu số.

Chưa đo mô hình fine-tune trên 200 mẫu đã dùng cho Gemini, nên không so trực tiếp hai bên. Phép thử truy xuất (300 đoạn) cho TF-IDF MRR 0,991, `bge-m3` 0,986, thêm reranker 0,977: bài thử quá dễ, không cho thấy cải thiện.

**Lưu ý khi đọc số liệu**

- Phép đo này cho sẵn bằng chứng đúng, nên chỉ đánh giá bước **kiểm chứng**, không đánh giá tìm nguồn hay cả hệ thống.
- 200 mẫu là nhỏ; chênh lệch vài điểm có thể do mẫu.

## 6. Hạn chế và hướng phát triển

**Vì sao chỉ đưa "Điểm tín hiệu tin cậy", không đưa "% thật/giả"?** Các tín hiệu Luồng 1 đo cách trình bày, không đo sự thật: một bài bịa đặt vẫn có thể văn phong chuẩn và nhiều số liệu. Trọng số do nhóm đặt, chưa được hiệu chỉnh trên dữ liệu, nên điểm không phải là xác suất.

**Hạn chế**
- Kiểm chứng phụ thuộc vào nguồn tìm được; tin quá mới có thể chưa có nguồn.
- Nhánh RSS vẫn có thể lấy lại chính bài gốc qua link Google News (`reports/review_round3.md`).
- Chưa đo được chất lượng truy xuất: phép thử hiện tại quá dễ (TF-IDF đã gần tối đa).
- App mặc định vẫn dùng mDeBERTa gốc; muốn dùng bản fine-tune phải đổi `NLI_MODEL`.
- Tín hiệu ReINTEL mặc định tắt và chưa đánh giá trên bài báo đầy đủ (dữ liệu huấn luyện là bài đăng mạng xã hội).

**Hướng phát triển:** đánh giá end-to-end trên bài báo thật; đo recall của bước truy xuất; hiệu chỉnh trọng số Luồng 1; phát hiện mâu thuẫn giữa nhiều nguồn.
