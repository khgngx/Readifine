# Báo cáo đánh giá (Agent B)

## Đang chờ
| Kết quả | Chờ gì |
|---|---|
| `baseline_mdeberta.{json,md}` | Agent A xuất `data/processed/vifactcheck_test.parquet` |
| `baseline_gemini.{json,md}` | File trên + `GEMINI_API_KEY` trong `.env` |
| `review_round1.md` | Agent A commit `scripts/prepare_data.py` và notebook 02–04 |

## Lệnh chạy baseline
Parquet bị gitignore nên không theo nhánh: khi chạy trong worktree `Readifine-claude`, đổi `--data` thành `../Readifine/data/processed/vifactcheck_test.parquet`.

```bash
uv run python scripts/evaluate.py --model MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 --data data/processed/vifactcheck_test.parquet --out reports/baseline_mdeberta.json
uv run python scripts/evaluate.py --model gemini --data data/processed/vifactcheck_test.parquet --limit 200 --out reports/baseline_gemini.json
```

## Lưu ý khi Agent A tích hợp
- `verify_claims_hf(claims, passages)` cần `passages` là các đoạn ngắn (vài câu); đoạn dài bị cắt ở 512 token.
- `source_urls` để trống vì đầu vào không kèm URL; nơi gọi tự gắn.
- `scikit-learn` và `pyarrow` hiện chỉ là dependency gián tiếp; nên khai báo trong `pyproject.toml`.
