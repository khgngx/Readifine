# Review vòng 3: các commit `e3bf973` → `82be304`

Kết luận: **không còn lỗi P0**. Còn 1 lỗi P1 ở nhánh tìm nguồn bằng RSS.

## Lỗi vòng 2 đã xử lý
| Mục | Trạng thái | Cách kiểm |
|---|---|---|
| P0 `hashlib_key` khi bỏ qua cache | Đã sửa | Chạy lại `streamlit.testing.AppTest`, không còn lỗi |
| `hf_sig` chỉ băm độ dài | Đã sửa (băm nội dung và danh sách claim) | Đọc code |
| Ghép verdict theo vị trí | Đã sửa (ghép theo nội dung claim) | Đọc code |
| HF Verifier chỉ đọc chữ của Gemini | Đã sửa (giải redirect, tải bài; `grounded_context` chỉ dùng khi không tải được gì) | Đọc code, chưa chạy với Gemini thật |
| Tìm nguồn không dùng model dự phòng | Đã sửa | Đọc code |
| Notebook lỗi float16 / model gated | Đã sửa (`.float()`, `uitnlp/visobert`) | Đọc code |

## P1
### 1. Bài gốc vẫn có thể tự xác nhận qua Google News
- `search.py` chỉ giải redirect cho `vertexaisearch`, không giải `news.google.com`.
- `_is_same_article_title` chỉ loại theo tiêu đề khi cùng host hoặc host đăng lại (`msn.com`).
- Đã kiểm: tiêu đề gốc + `" - VnExpress"` trên host `news.google.com` trả về `False`, tức không bị loại.
- Sửa: so tiêu đề cho cả host trong `_REDIRECT_HOSTS`.

## P2
2. `_is_same_article_title` cắt tiêu đề ở dấu ` - `, nên bản đăng lại của tiêu đề có gạch ngang (ví dụ "… metro Bến Thành - Suối Tiên") không bị loại. Đã kiểm với host `msn.com`.
3. Khi không tải được bài, đoạn bằng chứng là `snippet` do Gemini viết; nên đánh dấu trên giao diện.
4. `find_related_sources` vẫn nuốt mọi exception, không ghi log.
5. `nli.py`: một đoạn bất kỳ có contradiction ≥ 0.55 đủ kéo điểm tiêu đề xuống, kể cả khi đoạn đó nói chuyện khác. Nên thử với vài bài demo.
6. `pyproject.toml` chưa khai báo `scikit-learn` và `pyarrow` (việc A-3).
7. Notebook 02 train với `MAX_LENGTH = 256`, còn `evaluate.py` chấm ở 512. Chỉ ảnh hưởng các cặp dài hơn 256 token.
