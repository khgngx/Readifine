# Readifine — 10 câu hỏi phản biện và trả lời mẫu

## 1. Sao không chỉ gọi Gemini API mà phải thêm pipeline Hugging Face?
Trước fine-tune, Gemini mạnh hơn (Macro-F1 0,855 so với 0,791, cùng 200 mẫu). Sau fine-tune, mDeBERTa đạt 0,881 trên 1.447 mẫu, nhưng chưa đo trên đúng 200 mẫu đó nên chưa kết luận bên nào hơn. Ngoài ra Gemini phụ thuộc quota, mạng và không kiểm soát được mô hình. Pipeline mã nguồn mở chạy trên máy, tái lập được, fine-tune được, và cho một ý kiến thứ hai để người đọc thấy chỗ hai bên bất đồng.

## 2. Sao không kết luận "bài này 85% là thật"?
Luồng 1 đo cách trình bày, không đo sự thật. Trọng số do nhóm đặt và chưa hiệu chỉnh trên dữ liệu, nên điểm không phải xác suất. Đưa ra "% thật" sẽ làm người dùng tin quá mức.

## 3. NLI dùng để kiểm chứng như thế nào?
Đoạn bằng chứng là tiền đề, nhận định là giả thuyết. *Entailment* là được xác nhận, *contradiction* là mâu thuẫn, *neutral* là không đề cập. Code đọc tên nhãn từ `id2label` chứ không giả định thứ tự.

## 4. Bi-encoder và cross-encoder khác nhau thế nào?
Bi-encoder (`bge-m3`) mã hoá nhận định và đoạn văn riêng rẽ rồi so vector, nên nhanh và mã hoá trước được, nhưng kém chi tiết. Cross-encoder (`bge-reranker-v2-m3`) đọc cả cặp cùng lúc, attention nối trực tiếp từ hai bên, nên chính xác hơn nhưng phải chạy cho từng cặp. Vì vậy bi-encoder lọc 12 đoạn, cross-encoder chọn 3.

## 5. Xử lý đặc thù tiếng Việt ra sao?
Mô hình đa ngôn ngữ (mDeBERTa, bge) dùng tokenizer theo subword, không cần tách từ. PhoBERT cần tách từ; nhóm chuyển bộ phân loại ReINTEL sang ViSoBERT, vốn được huấn luyện cho văn bản mạng xã hội tiếng Việt và không cần tách từ.

## 6. Làm sao chắc không rò rỉ dữ liệu?
Kiểm tra trùng giữa train, dev, test trước khi huấn luyện. ReINTEL khử 88 bài trùng rồi mới chia; PhoNER tách dev từ train vì validation trùng test; ViFactCheck bỏ cặp train trùng với test. Còn một phần nhỏ đoạn bằng chứng của test xuất hiện trong train (khoảng 2%), nhóm ghi rõ trong báo cáo.

## 7. Đoạn văn dài ảnh hưởng gì đến NLI?
Đoạn dài chứa nhiều ý không liên quan làm loãng quan hệ suy ra, và phần vượt giới hạn token bị cắt. Nhóm chia thân bài thành các đoạn ngắn, chấm từng đoạn với tiêu đề rồi lấy đoạn ủng hộ mạnh nhất; nếu có đoạn mâu thuẫn mạnh hơn thì hạ điểm. Cách này có thể phạt nhầm khi một đoạn nói chuyện khác.

## 8. Vì sao dùng Macro-F1 mà không chỉ Accuracy?
Macro-F1 cho ba lớp trọng số bằng nhau, nên mô hình bỏ bê một lớp sẽ bị lộ. Điều này quan trọng nhất với ReINTEL, nơi lệch lớp khoảng 83/17: đoán toàn "đáng tin" vẫn đạt Accuracy cao.

## 9. Gemini có bịa nguồn (hallucination) không?
Có thể. Nhóm lọc bỏ URL không nằm trong danh sách nguồn tìm được, và cho bộ mã nguồn mở đọc đoạn bài báo tải về thay vì chỉ đọc tóm tắt của Gemini. Khi không tải được bài thì hệ thống vẫn phải dùng đoạn trích do Gemini viết; đây là hạn chế còn lại.

## 10. Con số đánh giá có phản ánh chất lượng cả hệ thống không?
Không. Phép đo cho sẵn bằng chứng đúng nên chỉ đo bước kiểm chứng. Lỗi ở bước rút nhận định hay tìm nguồn chưa được đo; đó là hướng phát triển tiếp theo.
