"""Tải và chuẩn hóa 6 bộ dữ liệu tiếng Việt từ Hugging Face theo Data Contract.

Data Contract (xem docs/ROADMAP.md):
- NLI / Fact-checking (`vifactcheck`, `vinli`, `xnli_vi`, `viwikifc`):
    data/processed/{dataset}_{split}.parquet
    cột: premise (str), hypothesis (str), label (str in {supported, refuted, nei}), source (str)
- Phân loại tin đáng tin (`reintel`):
    data/processed/reintel_{split}.parquet
    cột: text (str), label (int: 0=tin cậy, 1=không tin cậy), source (str)
- NER (`phoner`):
    data/processed/phoner_{split}.parquet
    cột: words (list[str]), tags (list[str])
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

import pandas as pd
from datasets import load_dataset
from sklearn.model_selection import train_test_split

OUT_DIR = Path("data/processed")

VIFACTCHECK_MAP = {0: "supported", 1: "refuted", 2: "nei"}
VINLI_MAP = {"entailment": "supported", "contradiction": "refuted", "neutral": "nei"}
VIWIKIFC_MAP = {
    "Supports": "supported",
    "Refutes": "refuted",
    "Not_Enough_Information": "nei",
}
# facebook/xnli ClassLabel order: 0=entailment, 1=neutral, 2=contradiction
XNLI_MAP = {0: "supported", 1: "nei", 2: "refuted"}


def _clean_text(value: object) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _save_parquet(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False)
    print(f"  -> Saved {path} ({len(df)} rows)")


def _print_nli_stats(name: str, split: str, df: pd.DataFrame) -> None:
    counts = dict(Counter(df["label"]))
    print(f"  [{name}:{split}] n={len(df)} labels={counts}")


def _norm_key(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def prepare_vifactcheck(out_dir: Path) -> dict[str, dict]:
    print("=== 1/6 ViFactCheck (tranthaihoa/vifactcheck) ===")
    ds = load_dataset("tranthaihoa/vifactcheck")
    test_pairs = {
        (
            _norm_key(_clean_text(ex.get("Evidence")) or _clean_text(ex.get("Context"))),
            _norm_key(_clean_text(ex.get("Statement"))),
        )
        for ex in ds["test"]
    }
    stats: dict[str, dict] = {}
    for hf_split, out_split in [("train", "train"), ("dev", "dev"), ("test", "test")]:
        rows = []
        dropped_leak = 0
        for ex in ds[hf_split]:
            label = VIFACTCHECK_MAP.get(ex["labels"])
            premise = _clean_text(ex.get("Evidence")) or _clean_text(ex.get("Context"))
            hypothesis = _clean_text(ex.get("Statement"))
            if label is None or not premise or not hypothesis:
                continue
            if out_split == "train" and (_norm_key(premise), _norm_key(hypothesis)) in test_pairs:
                dropped_leak += 1
                continue
            rows.append(
                {
                    "premise": premise,
                    "hypothesis": hypothesis,
                    "label": label,
                    "source": "vifactcheck",
                }
            )
        if dropped_leak:
            print(f"  [vifactcheck:train] dropped exact test-overlap pairs={dropped_leak}")
        df = pd.DataFrame(rows)
        _print_nli_stats("vifactcheck", out_split, df)
        _save_parquet(df, out_dir / f"vifactcheck_{out_split}.parquet")
        stats[out_split] = {"n": len(df), "labels": dict(Counter(df["label"]))}
    return stats


def prepare_vinli(out_dir: Path) -> dict[str, dict]:
    print("=== 2/6 ViNLI (presencesw/vinli_4_label) ===")
    ds = load_dataset("presencesw/vinli_4_label")
    stats: dict[str, dict] = {}
    for hf_split, out_split in [("train", "train"), ("dev", "dev"), ("test", "test")]:
        rows = []
        dropped_other = 0
        for ex in ds[hf_split]:
            raw_label = _clean_text(ex.get("gold_label")).lower()
            if raw_label == "other":
                dropped_other += 1
                continue
            label = VINLI_MAP.get(raw_label)
            premise = _clean_text(ex.get("sentence1"))
            hypothesis = _clean_text(ex.get("sentence2"))
            if label is None or not premise or not hypothesis:
                continue
            rows.append(
                {
                    "premise": premise,
                    "hypothesis": hypothesis,
                    "label": label,
                    "source": "vinli",
                }
            )
        df = pd.DataFrame(rows)
        print(f"  [vinli:{out_split}] dropped 'other'={dropped_other}")
        _print_nli_stats("vinli", out_split, df)
        _save_parquet(df, out_dir / f"vinli_{out_split}.parquet")
        stats[out_split] = {"n": len(df), "labels": dict(Counter(df["label"]))}
    return stats


def prepare_viwikifc(out_dir: Path) -> dict[str, dict]:
    print("=== 3/6 ViWikiFC (High-Will/ViWikiFC) ===")
    ds = load_dataset("High-Will/ViWikiFC")
    stats: dict[str, dict] = {}
    for hf_split, out_split in [("train", "train"), ("dev", "dev"), ("test", "test")]:
        rows = []
        for ex in ds[hf_split]:
            label = VIWIKIFC_MAP.get(_clean_text(ex.get("gold_label")))
            premise = _clean_text(ex.get("evidence")) or _clean_text(ex.get("context"))
            hypothesis = _clean_text(ex.get("claim"))
            if label is None or not premise or not hypothesis:
                continue
            rows.append(
                {
                    "premise": premise,
                    "hypothesis": hypothesis,
                    "label": label,
                    "source": "viwikifc",
                }
            )
        df = pd.DataFrame(rows)
        _print_nli_stats("viwikifc", out_split, df)
        _save_parquet(df, out_dir / f"viwikifc_{out_split}.parquet")
        stats[out_split] = {"n": len(df), "labels": dict(Counter(df["label"]))}
    return stats


def prepare_xnli_vi(out_dir: Path, train_limit: int = 15000, seed: int = 42) -> dict[str, dict]:
    print(f"=== 4/6 XNLI-vi (facebook/xnli, config=vi, train_limit={train_limit}) ===")
    ds = load_dataset("facebook/xnli", "vi")
    stats: dict[str, dict] = {}
    for hf_split, out_split in [("train", "train"), ("validation", "dev"), ("test", "test")]:
        rows = []
        for ex in ds[hf_split]:
            label = XNLI_MAP.get(ex["label"])
            premise = _clean_text(ex.get("premise"))
            hypothesis = _clean_text(ex.get("hypothesis"))
            if label is None or not premise or not hypothesis:
                continue
            rows.append(
                {
                    "premise": premise,
                    "hypothesis": hypothesis,
                    "label": label,
                    "source": "xnli_vi",
                }
            )
        df = pd.DataFrame(rows)
        if out_split == "train" and train_limit > 0 and len(df) > train_limit:
            per_class = train_limit // 3
            parts = [
                group.sample(n=min(len(group), per_class), random_state=seed)
                for _, group in df.groupby("label")
            ]
            df = pd.concat(parts, ignore_index=True).sample(frac=1.0, random_state=seed)
            df = df.reset_index(drop=True)
        _print_nli_stats("xnli_vi", out_split, df)
        _save_parquet(df, out_dir / f"xnli_vi_{out_split}.parquet")
        stats[out_split] = {"n": len(df), "labels": dict(Counter(df["label"]))}
    return stats


def prepare_reintel(out_dir: Path, seed: int = 42) -> dict[str, dict]:
    print("=== 5/6 ReINTEL (ReliableAI/ReINTEL) ===")
    ds = load_dataset("ReliableAI/ReINTEL")
    # Lưu ý: tập test chính thức của ReliableAI/ReINTEL không có nhãn (toàn bộ là None),
    # nên chỉ dùng tập train có nhãn rồi chia stratified 80/10/10 thành train/dev/test.
    rows = []
    seen_texts: set[str] = set()
    skipped_unlabeled = 0
    dropped_dups = 0
    for ex in ds["train"]:
        raw_label = ex.get("label")
        text = _clean_text(ex.get("post_message"))
        if raw_label is None or not text:
            skipped_unlabeled += 1
            continue
        label = int(raw_label)
        if label not in (0, 1):
            continue
        norm = _norm_key(text)
        if norm in seen_texts:
            dropped_dups += 1
            continue
        seen_texts.add(norm)
        rows.append({"text": text, "label": label, "source": "reintel"})

    full_df = pd.DataFrame(rows)
    print(
        f"  [reintel] usable unique train={len(full_df)} "
        f"(skipped={skipped_unlabeled}, dups={dropped_dups}), "
        f"labels={dict(Counter(full_df['label']))}"
    )

    train_df, temp_df = train_test_split(
        full_df,
        test_size=0.2,
        random_state=seed,
        stratify=full_df["label"],
    )
    dev_df, test_df = train_test_split(
        temp_df,
        test_size=0.5,
        random_state=seed,
        stratify=temp_df["label"],
    )

    stats: dict[str, dict] = {}
    for split_name, split_df in [("train", train_df), ("dev", dev_df), ("test", test_df)]:
        split_df = split_df.reset_index(drop=True)
        counts = dict(Counter(split_df["label"]))
        print(f"  [reintel:{split_name}] n={len(split_df)} labels={counts}")
        _save_parquet(split_df, out_dir / f"reintel_{split_name}.parquet")
        stats[split_name] = {"n": len(split_df), "labels": counts}
    return stats


def prepare_phoner(out_dir: Path, seed: int = 42) -> dict[str, dict]:
    print("=== 6/6 PhoNER_COVID19 (hungphongtrn/PhoNer_Covid19) ===")
    ds = load_dataset("hungphongtrn/PhoNer_Covid19")
    # Bản HF có validation trùng 100% với test -> tách 10% dev từ train để tránh rò rỉ.
    split_train_dev = ds["train"].train_test_split(test_size=0.1, seed=seed)
    split_map = {
        "train": split_train_dev["train"],
        "dev": split_train_dev["test"],
        "test": ds["test"],
    }
    stats: dict[str, dict] = {}
    for out_split, hf_ds in split_map.items():
        rows = [
            {"words": list(ex["words"]), "tags": list(ex["tags"])}
            for ex in hf_ds
            if ex.get("words") and ex.get("tags")
        ]
        df = pd.DataFrame(rows)
        print(f"  [phoner:{out_split}] n={len(df)}")
        _save_parquet(df, out_dir / f"phoner_{out_split}.parquet")
        stats[out_split] = {"n": len(df)}
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Chuẩn hóa 6 bộ dữ liệu HF cho Readifine")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument(
        "--xnli-train-limit",
        type=int,
        default=15000,
        help="Số mẫu train tối đa lấy cân bằng 3 lớp từ XNLI-vi (0 = lấy hết).",
    )
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    prepare_vifactcheck(args.out_dir)
    prepare_vinli(args.out_dir)
    prepare_viwikifc(args.out_dir)
    prepare_xnli_vi(args.out_dir, train_limit=args.xnli_train_limit, seed=args.seed)
    prepare_reintel(args.out_dir, seed=args.seed)
    prepare_phoner(args.out_dir, seed=args.seed)
    print("Hoàn tất chuẩn hóa toàn bộ 6 bộ dữ liệu!")


if __name__ == "__main__":
    main()
