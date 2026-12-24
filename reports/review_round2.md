# Review vòng 2: code giai đoạn 3 của Agent A

Phạm vi: `68ef6f9`, `ffafed3`, `fac5617` (main). Gộp vào `feat/claude`: `pytest` 26 pass, `ruff` sạch.
Mức độ: **P0** hỏng chức năng · **P1** kết quả đối chiếu có thể sai · **P2** nên sửa.

## Vòng 1: đã xử lý
- P0 float16 và `HUB_REPO_ID`: đã sửa (notebook 02, 03, 04).
- NER nhận thêm `NAME` là `PER`; PhoNER tách dev từ train (4524/503/2000); ReINTEL khử trùng trước khi chia (3426/428/429); bỏ cặp ViFactCheck trùng khỏi train (5061).
- Tập `vifactcheck_test` vẫn 1447 dòng, nên baseline cũ còn dùng được.
- Chưa sửa: ghim `revision` cho `load_dataset` (P2).

## P0

### 1. `app.py:146-154`: tick "Bỏ qua cache" là phân tích URL báo lỗi
- `hashlib_key` chỉ được gán (walrus) ở nhánh không bỏ qua cache, nhưng `save_cached` luôn dùng nó.
- Tái hiện bằng `streamlit.testing.AppTest`: `name 'hashlib_key' is not defined`.
- Sửa: tính `key = article_cache_key(...)` thành một dòng riêng trước `if`.

## P1
Mục 2–3 suy ra từ việc đọc code, chưa chạy với Gemini/RSS thật.

### 2. HF Verifier ở nhánh Gemini không đọc bài báo thật
- URL grounding là link chuyển hướng `vertexaisearch`, mà `search.py:314` bỏ qua các host này.
- Đoạn văn còn lại là `snippet` và `grounded_context` (`search.py:328`), đều do Gemini viết ra.
- Hệ quả: cột "đồng thuận Gemini ↔ HF" không phải kiểm chứng độc lập.
- Sửa: theo redirect để lấy URL thật rồi tải bài; không đưa `grounded_context` vào đoạn bằng chứng.

### 3. Bài gốc có thể được dùng để xác nhận chính nó
- `search.py:147` và `:240` so URL bài gốc với URL chuyển hướng (`vertexaisearch`, `news.google.com`) nên không bao giờ khớp.
- Sửa: giải redirect trước khi so; so thêm tiêu đề cho mọi host, không chỉ `msn.com`.

### 4. `app.py:164`: cache HF trả kết quả cũ
- `hf_sig` chỉ lấy **độ dài** văn bản đối chiếu: hai văn bản khác nhau cùng độ dài dùng chung cache.
- `hf_sig` cũng không chứa danh sách nhận định: Gemini chạy lại ra nhận định khác thì bảng HF vẫn là của lần trước, và `zip` ở `app.py:340` so lệch cặp.
- Sửa: băm nội dung văn bản đối chiếu và danh sách claim vào `hf_sig`.

## P2
5. `search.py:205` gọi thẳng model chính, không dùng `generate_with_fallback`.
6. `search.py:250` nuốt mọi exception (kể cả sai key) rồi chuyển RSS, không ghi log.
7. `app.py:340` ghép verdict theo vị trí; Gemini có thể trả thiếu hoặc đổi thứ tự.
8. Đổi model khi lỗi là im lặng: báo cáo không cho biết model nào đã trả lời, và cache khoá theo model chính.
9. RSS gửi tiêu đề bài (kể cả bài người dùng dán) sang Bing/Google News; nên ghi trong README.
10. Model mặc định đổi sang `gemini-3.8-flash`; baseline trong `reports/` chạy bằng `gemini-2.5-flash`.

## Đã kiểm tra, không thấy lỗi
- `http_options` mới của client không làm mất retry riêng của `scripts/evaluate.py` (SDK ưu tiên retry theo từng request).
- Lọc URL bịa trong `verify_claims`; khớp từ giật tít theo ranh giới từ; NLI nhận cả nhãn `supported`.
