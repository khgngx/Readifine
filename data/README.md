# Dữ liệu huấn luyện & đánh giá (Readifine)

Tất cả các file `.parquet` trong `data/processed/` được sinh tự động bằng:

```bash
uv run python scripts/prepare_data.py
```

Thư mục `data/processed/` và `data/raw/` được đưa vào `.gitignore` để giữ gọn repo.

## Định dạng dữ liệu chung (Data Contract)

| Nhóm | Đường dẫn | Cột |
|---|---|---|
| NLI / Fact-checking (`vifactcheck`, `vinli`, `xnli_vi`, `viwikifc`) | `data/processed/{dataset}_{split}.parquet` | `premise: str`, `hypothesis: str`, `label: str` ∈ `{supported, refuted, nei}`, `source: str` |
| Phân loại tin đáng tin (`reintel`) | `data/processed/reintel_{split}.parquet` | `text: str`, `label: int` (`0` = tin cậy, `1` = không tin cậy), `source: str` |
| NER (`phoner`) | `data/processed/phoner_{split}.parquet` | `words: list[str]`, `tags: list[str]` |

## Thống kê các bộ dữ liệu đã chuẩn hóa

| Bộ dữ liệu | HF ID | Train | Dev | Test | Quy tắc chuẩn hóa nhãn & lưu ý |
|---|---|---:|---:|---:|---|
| **ViFactCheck** | `tranthaihoa/vifactcheck` | 5.061 | 723 | 1.447 | `0→supported`, `1→refuted`, `2→nei`; `premise = Evidence` (fallback `Context`), `hypothesis = Statement`; đã loại 1 cặp trùng với `test`. Giấy phép MIT. **Dùng làm bộ test chính.** |
| **ViNLI** | `presencesw/vinli_4_label` | 18.282 | 2.255 | 2.264 | `entailment→supported`, `contradiction→refuted`, `neutral→nei`; **đã lọc bỏ nhãn `other`** (6.094 train / 754 dev / 727 test). |
| **ViWikiFC** | `High-Will/ViWikiFC` | 16.738 | 2.090 | 2.091 | `Supports→supported`, `Refutes→refuted`, `Not_Enough_Information→nei`; `premise = evidence` (fallback `context`), `hypothesis = claim`. |
| **XNLI-vi** | `facebook/xnli` (`vi`) | 15.000 | 2.490 | 5.010 | `0→supported`, `1→nei`, `2→refuted`. Train lấy mẫu cân bằng 5.000 mẫu/lớp (có thể đổi bằng `--xnli-train-limit`). |
| **ReINTEL** | `ReliableAI/ReINTEL` | 3.426 | 428 | 429 | Bản sao phục vụ học thuật. Tập `test` chính thức không có nhãn (`None`), nên dùng `train` có nhãn sau khi khử 88 bài trùng lặp (4.283 mẫu duy nhất: `{0: 3562, 1: 721}`), chia **stratified 80/10/10** (seed 42). |
| **PhoNER_COVID19** | `hungphongtrn/PhoNer_Covid19` | 4.524 | 503 | 2.000 | Bản trên HF có `validation` trùng 100% với `test` → `prepare_data.py` tự tách 10% `dev` sạch từ `train` (seed 42), giữ nguyên `test` để tránh rò rỉ dữ liệu. |

## Phân bố nhãn chi tiết

- **ViFactCheck train:** `supported`: 1.751 · `refuted`: 1.658 · `nei`: 1.652
- **ViFactCheck dev:** `supported`: 256 · `refuted`: 244 · `nei`: 223
- **ViFactCheck test:** `supported`: 508 · `refuted`: 468 · `nei`: 471
- **ViNLI train:** `supported`: 6.094 · `refuted`: 6.094 · `nei`: 6.094
- **ViWikiFC train:** `supported`: 5.594 · `refuted`: 5.573 · `nei`: 5.571
- **XNLI-vi train:** `supported`: 5.000 · `refuted`: 5.000 · `nei`: 5.000
- **ReINTEL train:** `0`: 2.849 · `1`: 577 (lệch lớp ~83/17 → nên dùng `class_weight` hoặc `pos_weight` khi fine-tune)
- **ReINTEL dev:** `0`: 356 · `1`: 72
- **ReINTEL test:** `0`: 357 · `1`: 72
