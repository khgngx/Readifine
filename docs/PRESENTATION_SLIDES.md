# Readifine — Nội dung thuyết trình

## Slide 1: Readifine

- Kiểm tra tín hiệu tin cậy và đối chiếu nguồn cho tin tức tiếng Việt
- Streamlit · Hugging Face · Gemini

**Lời dẫn thuyết trình (Speaker notes):** Em xin giới thiệu Readifine, công cụ hỗ trợ người đọc kiểm tra một bài báo tiếng Việt. Công cụ không tự phán "thật hay giả", mà chỉ ra các dấu hiệu và đối chiếu với nguồn khác. Người đọc vẫn là người quyết định.

## Slide 2: Bài toán

- Automated Fact-Checking: rút nhận định → tìm bằng chứng → kiểm chứng
- Ba nhãn: được xác nhận / mâu thuẫn / không đề cập
- Kiểm chứng = Natural Language Inference

**Lời dẫn thuyết trình (Speaker notes):** Bài toán được chia thành ba bước, theo hướng của bộ dữ liệu FEVER. Bước cuối cùng chính là suy luận ngôn ngữ tự nhiên: bằng chứng có suy ra, phủ định, hay không liên quan đến nhận định. Với tiếng Việt, khó khăn chính là dữ liệu gán nhãn còn ít.

## Slide 3: Kiến trúc hai luồng

- Luồng 1: đọc bên trong bài báo
- Luồng 2: đối chiếu bên ngoài
- Kết quả đặt cạnh nhau, kèm giải thích

**Lời dẫn thuyết trình (Speaker notes):** Luồng 1 chỉ nhìn vào chính bài báo, chạy trên máy. Luồng 2 đi tìm nguồn khác để đối chiếu từng nhận định. Tách hai luồng vì một bài viết chỉn chu vẫn có thể sai sự thật.

## Slide 4: Luồng 1 — Tín hiệu nội tại

- Tiêu đề ↔ nội dung (NLI) — 35%
- Dẫn nguồn và thực thể (NER) — 30%
- Ngôn ngữ giật tít — 20%
- Số liệu, ngày tháng — 15%

**Lời dẫn thuyết trình (Speaker notes):** Mỗi tín hiệu cho một điểm từ 0 đến 1 và một câu giải thích. Điểm tổng là trung bình có trọng số. Đây là điểm về cách trình bày, không phải xác suất bài báo đúng.

## Slide 5: Luồng 2 — Đối chiếu nguồn

- Gemini rút tối đa 6 nhận định
- Google Search Grounding, dự phòng bằng RSS
- Hai bộ kiểm chứng: Gemini và mã nguồn mở
- `bge-m3` → reranker → NLI

**Lời dẫn thuyết trình (Speaker notes):** Sau khi có nguồn, nhóm chạy hai bộ kiểm chứng song song để so sánh. Bộ mã nguồn mở đi từ rẻ đến đắt: embedding lọc nhanh, cross-encoder đọc kỹ, rồi NLI phán quyết. Nhờ vậy mô hình nặng chỉ chạy trên vài đoạn tốt nhất.

## Slide 6: Các mô hình và kiến trúc

- Encoder: mDeBERTa, ELECTRA, ViSoBERT
- Bi-encoder: bge-m3 · Cross-encoder: bge-reranker
- Encoder–decoder: ViT5 (demo trong notebook)
- Mô hình sinh: Gemini

**Lời dẫn thuyết trình (Speaker notes):** Mỗi bài toán dùng họ kiến trúc phù hợp: phân loại và gán nhãn dùng encoder, sinh văn bản dùng mô hình sinh. ViT5 hiện chỉ nằm trong notebook demo, chưa chạy trong app. ViSoBERT được huấn luyện cho ReINTEL và là tín hiệu tuỳ chọn, mặc định tắt.

## Slide 7: Dữ liệu

- 6 bộ tiếng Việt, một định dạng chung
- Bộ test chính: ViFactCheck, 1.447 mẫu
- Khử trùng lặp, chống rò rỉ train/test

**Lời dẫn thuyết trình (Speaker notes):** Nhóm phát hiện vài vấn đề khi chuẩn hoá. Tập test của ReINTEL không có nhãn và có 88 bài trùng, còn PhoNER có tập validation trùng hoàn toàn với test. Nếu không xử lý thì điểm số sẽ cao giả tạo.

## Slide 8: Thực nghiệm

| ViFactCheck test (1.447 mẫu) | Macro-F1 |
|---|---|
| mDeBERTa zero-shot | 0,776 |
| mDeBERTa **fine-tune** | **0,881** |

- ReINTEL: 0,454 (đoán lớp đa số) → **0,776**
- Gemini 2.5 Flash: 0,855 (trên 200 mẫu, không so trực tiếp)

**Lời dẫn thuyết trình (Speaker notes):** Sau khi fine-tune, Macro-F1 kiểm chứng tăng khoảng 10 điểm trên cùng tập test. Bộ phân loại ReINTEL cũng vượt xa cách đoán lớp đa số. Điểm của Gemini đo trên tập nhỏ hơn nên nhóm không so hơn thua. Phép đo cho sẵn bằng chứng, nên chỉ đánh giá bước kiểm chứng.

## Slide 9: Demo

- Dán URL hoặc nội dung bài báo
- Đọc điểm tín hiệu và giải thích
- So hai bảng kiểm chứng

**Lời dẫn thuyết trình (Speaker notes):** Em sẽ phân tích một bài thật để thầy cô thấy từng bước. Kết quả được lưu cache, nên chạy lại sẽ nhanh hơn. Nếu mạng yếu, em dùng tab dán nội dung.

## Slide 10: Hạn chế và hướng phát triển

- Không kết luận "% thật/giả"
- Phụ thuộc nguồn tìm được; chưa đo bước truy xuất
- Tiếp theo: đánh giá end-to-end, đo trên bài báo thật

**Lời dẫn thuyết trình (Speaker notes):** Công cụ hỗ trợ người đọc chứ không thay người đọc. Điểm yếu lớn nhất là chưa đo được cả hệ thống trên bài báo thật, mới đo riêng bước kiểm chứng. Đó là việc nhóm muốn làm tiếp theo. Em xin cảm ơn.
