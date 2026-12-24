# Readifine — Kế hoạch triển khai

Mục tiêu: **Antigravity** và **Claude** cùng làm song song toàn bộ phần kỹ thuật (chạy thật + bảng kết quả trước/sau fine-tune); xong kỹ thuật mới chuyển sang báo cáo và slide.

## Nguyên tắc làm song song
1. **Mỗi bên giữ một nhóm file riêng.** Không bên nào sửa file của bên kia.
2. **Chốt trước định dạng dữ liệu chung** (Data Contract) để Claude viết code chấm điểm ngay mà không phải đợi dữ liệu.
3. **Claude làm trong git worktree riêng** (`../Readifine-claude`, branch `feat/claude`). Antigravity làm trên `main`. Bạn merge khi mỗi giai đoạn xong.

## Định dạng dữ liệu chung (Data Contract)
| Nhóm dữ liệu | Đường dẫn | Cột |
|---|---|---|
| NLI / Fact-checking (ViFactCheck, ViNLI, XNLI-vi, ViWikiFC) | `data/processed/{dataset}_{split}.parquet` | `premise: str`, `hypothesis: str`, `label: str` ∈ `{supported, refuted, nei}`, `source: str` |
| Phân loại tin đáng tin (ReINTEL) | `data/processed/reintel_{split}.parquet` | `text: str`, `label: int` (`0` = tin cậy, `1` = không tin cậy), `source: str` |
| NER (PhoNER_COVID19) | `data/processed/phoner_{split}.parquet` | `words: list[str]`, `tags: list[str]` |

## Sơ đồ song song (2 làn)
```mermaid
flowchart LR
    subgraph A["Antigravity (main)"]
        A1["GĐ1: prepare_data.py (6 bộ)"] --> A2["GĐ2: Notebooks 02, 03, 04"] --> A3["GĐ3: Luồng 2 thật, gắn hf_verifier, cache"] --> A4["GĐ4: Gắn NLI fine-tune"] --> A5["GĐ5: Gắn ReINTEL & sửa lỗi"]
    end
    subgraph B["Claude (feat/claude)"]
        B1["GĐ1: scripts/evaluate.py"] --> B2["GĐ2: Baseline & hf_verifier.py"] --> B3["GĐ3: Tests & review vòng 1"] --> B4["GĐ4: Chấm sau fine-tune"] --> B5["GĐ5: Review cuối & full test"]
    end
    U["GĐ0: Key, HF token, push"] --> A1
    U --> B1
    A1 --> B2
    A2 --> C["Colab: chạy NB 02 (~1,5g)"]
    C --> B4
    C --> A4
    B5 --> R["GĐ6: Báo cáo & slide"]
    A5 --> R
```

## Phân chia theo giai đoạn
| Giai đoạn | 🤖 Antigravity | 🧠 Claude | 👤 Bạn | Kiểu |
|---|---|---|---|---|
| **0** (10 phút) | — | — | Dán Gemini key, tạo HF token, `git push` | Tuần tự |
| **1** (~1 giờ) | Tải 6 bộ dữ liệu, chuẩn hóa thành parquet theo Data Contract, viết `data/README.md` | Viết `scripts/evaluate.py`: chấm bất kỳ model NLI nào hoặc Gemini (Accuracy, Macro-F1, ma trận nhầm lẫn) | — | **Song song** |
| **2** (~1 giờ) | Viết 3 notebook fine-tune: `02` ViFactCheck+ViNLI, `03` ReINTEL, `04` NER | Chạy **baseline** (model gốc chưa fine-tune và Gemini) trên test ViFactCheck. Viết `hf_verifier.py` (`bge-m3` + reranker + NLI) | — | **Song song** |
| **3** (~1,5 giờ, trong lúc Colab train) | Cho Luồng 2 chạy với bài VnExpress thật, sửa prompt, gắn `hf_verifier` vào app, thêm cache | Viết test cho `hf_verifier`, review code GĐ1–2 của Antigravity | **Chạy notebook 02 trên Colab** | **Song song** |
| **4** (~30 phút) | Đổi `NLI_MODEL` sang model đã fine-tune, chạy lại app | Chấm điểm model đã fine-tune, làm bảng **trước / sau** | Báo khi Colab xong, rồi chạy notebook 03 | Tuần tự (chờ Colab) |
| **5** (~30 phút) | Gắn model ReINTEL vào Luồng 1, sửa các lỗi Claude chỉ ra | Review toàn bộ lần cuối, chạy lại toàn bộ test | — | Song song |
| **6** | Báo cáo và slide (chỉ làm sau khi kỹ thuật xong) | | | |

## Ai giữ file nào
- **Antigravity:** `scripts/prepare_data.py`, `data/`, `notebooks/`, `app.py`, `readifine/cross_check/` (trừ `hf_verifier.py`), `readifine/logic_check/`
- **Claude:** `scripts/evaluate.py`, `reports/`, `readifine/cross_check/hf_verifier.py`, `tests/test_hf_verifier.py`, `tests/test_evaluate.py`
- **Dùng chung, chỉ Claude được sửa:** `readifine/schemas.py`

## Đường găng (chỗ thực sự phải đợi nhau)
`Bạn dán key` → `Antigravity làm xong dữ liệu` → `Notebook 02` → **`Colab train (~1,5 giờ)`** → `Claude chấm điểm sau fine-tune` → `Báo cáo & slide`

## Dữ liệu fine-tune (tải ngay từ Hugging Face, không cần đăng ký)
| Bộ | HF ID | Train / Dev / Test | Dùng cho |
|---|---|---|---|
| ViFactCheck | `tranthaihoa/vifactcheck` | 5.062 / 723 / 1.447 | Kiểm chứng claim↔evidence + **bộ test chính** (MIT) |
| ViNLI | `presencesw/vinli_4_label` | 24.376 / 3.009 / 2.991 | Fine-tune NLI (lọc nhãn "other") |
| XNLI-vi | `facebook/xnli` (config `vi`) | 392k / 2.490 / 5.010 | Bổ sung NLI (lấy mẫu con) |
| ViWikiFC | `High-Will/ViWikiFC` | 16.738 / 2.090 / 2.091 | Kiểm chứng (Wikipedia) |
| ReINTEL | `ReliableAI/ReINTEL` | 4.372 / 3.288 | Phân loại tin đáng tin (Luồng 1) — bản sao, chỉ học thuật; kiểm tra test có nhãn |
| PhoNER_COVID19 | `hungphongtrn/PhoNer_Covid19` | 5.027 / 2.000 / 2.000 | NER (tùy chọn) |

## Cách tạo không gian riêng cho Claude
```bash
cd /Users/khgngx/Source/Readifine && git worktree add ../Readifine-claude -b feat/claude
```
Mở Claude trong thư mục `../Readifine-claude` và dán nội dung file [`docs/CLAUDE_BRIEF.md`](CLAUDE_BRIEF.md).
