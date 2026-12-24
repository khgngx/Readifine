# Báo cáo đánh giá (Agent B)

## Đã có
- `baseline_mdeberta.{json,md}`: mDeBERTa chưa fine-tune trên ViFactCheck test (1447 mẫu): Accuracy 0.7816, Macro-F1 0.7827.
- `baseline_gemini.{json,md}` và `baseline_mdeberta_n200.{json,md}`: so trên cùng 200 mẫu (seed 42).

| Model (200 mẫu) | Accuracy | Macro-F1 |
|---|---|---|
| Gemini (`gemini-2.5-flash`) | 0.8600 | 0.8554 |
| mDeBERTa chưa fine-tune | 0.7900 | 0.7910 |

- `review_round1.md`: nhận xét cho Agent A (P0 đã được sửa).
- `review_round2.md`: review cache, tìm nguồn và app; còn 1 lỗi P0 trong `app.py`.

## Đang chờ
| Kết quả | Chờ gì |
|---|---|
| `finetuned_*.{json,md}`, `comparison.md` | Model fine-tune từ Colab |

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
