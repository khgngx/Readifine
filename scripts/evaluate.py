"""Chấm một model NLI (Hugging Face) hoặc Gemini trên tập parquet theo Data Contract.

uv run python scripts/evaluate.py --model <hf_id|gemini> \
    --data data/processed/vifactcheck_test.parquet [--limit N] --out reports/<name>.json
"""

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd
from pydantic import BaseModel
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from readifine.config import get_settings
from readifine.cross_check.hf_verifier import NliLabel, to_canonical_label

LABELS: list[NliLabel] = ["supported", "refuted", "nei"]
REQUIRED_COLUMNS = ("premise", "hypothesis", "label")
SAMPLE_SEED = 42
GEMINI_TIMEOUT_MS = 60_000


class _GeminiLabel(BaseModel):
    label: NliLabel


def load_data(path: Path, limit: int | None = None) -> pd.DataFrame:
    """Đọc parquet, kiểm tra đúng Data Contract và lấy mẫu cố định nếu có `limit`."""
    frame = pd.read_parquet(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in frame.columns]
    if missing:
        raise ValueError(f"{path} thiếu cột {missing}; hiện có {list(frame.columns)}.")
    if frame[list(REQUIRED_COLUMNS)].isnull().any().any():
        raise ValueError(f"{path} có ô trống trong các cột {list(REQUIRED_COLUMNS)}.")
    unknown = sorted(set(frame["label"]) - set(LABELS), key=str)
    if unknown:
        raise ValueError(f"{path} có nhãn ngoài {LABELS}: {unknown}.")
    if frame.empty:
        raise ValueError(f"{path} không có dòng nào.")
    # Lấy mẫu ngẫu nhiên (seed cố định) thay vì N dòng đầu, tránh lệch lớp nếu file đã sắp xếp.
    if limit is not None and limit < len(frame):
        frame = frame.sample(n=limit, random_state=SAMPLE_SEED)
    return frame.reset_index(drop=True)


def _load_pipeline(model_name: str) -> Any:
    from transformers import pipeline

    return pipeline("text-classification", model=model_name)


def predict_hf(model_name: str, frame: pd.DataFrame, batch_size: int = 16) -> list[NliLabel]:
    """Dự đoán bằng model phân loại cặp câu trên Hugging Face."""
    classifier = _load_pipeline(model_name)
    # Ánh xạ theo tên nhãn trong config; báo lỗi ngay nếu model không phải model NLI.
    label_map = {
        name: to_canonical_label(name) for name in classifier.model.config.id2label.values()
    }
    inputs = [{"text": row.premise, "text_pair": row.hypothesis} for row in frame.itertuples()]
    outputs = classifier(inputs, batch_size=batch_size, truncation=True, max_length=512)
    return [label_map[output["label"]] for output in outputs]


def predict_gemini(frame: pd.DataFrame) -> list[NliLabel]:
    """Dự đoán bằng Gemini, mỗi cặp một request với structured output."""
    from google.genai import types

    from readifine.cross_check.gemini_client import get_client

    client = get_client()
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=_GeminiLabel,
        temperature=0.0,
        http_options=types.HttpOptions(
            timeout=GEMINI_TIMEOUT_MS,
            # Backoff đủ dài để vượt qua giới hạn request/phút của gói miễn phí.
            retry_options=types.HttpRetryOptions(attempts=6, initial_delay=2.0, max_delay=60.0),
        ),
    )
    predictions: list[NliLabel] = []
    for index, row in enumerate(frame.itertuples(), start=1):
        prompt = (
            "Chỉ dựa trên BẰNG CHỨNG, hãy phân loại NHẬN ĐỊNH:\n"
            "- supported: bằng chứng xác nhận nhận định.\n"
            "- refuted: bằng chứng mâu thuẫn với nhận định.\n"
            "- nei: bằng chứng không đủ để kết luận.\n\n"
            f"BẰNG CHỨNG: {row.premise}\n\nNHẬN ĐỊNH: {row.hypothesis}"
        )
        response = client.models.generate_content(
            model=get_settings().gemini_model, contents=prompt, config=config
        )
        if response.parsed is None:
            raise RuntimeError(f"Gemini không trả về nhãn hợp lệ ở mẫu {index}: {response.text!r}")
        predictions.append(_GeminiLabel.model_validate(response.parsed).label)
        if index % 20 == 0:
            print(f"Gemini: {index}/{len(frame)}")
    return predictions


def compute_metrics(gold: list[str], predicted: list[str]) -> dict[str, Any]:
    """Accuracy, Macro-F1, P/R/F1 từng lớp và ma trận nhầm lẫn (hàng = nhãn thật)."""
    precision, recall, f1, support = precision_recall_fscore_support(
        gold, predicted, labels=LABELS, average=None, zero_division=0
    )
    return {
        "accuracy": float(accuracy_score(gold, predicted)),
        "macro_f1": float(f1.mean()),
        "per_class": {
            label: {
                "precision": float(precision[i]),
                "recall": float(recall[i]),
                "f1": float(f1[i]),
                "support": int(support[i]),
            }
            for i, label in enumerate(LABELS)
        },
        "labels": list(LABELS),
        "confusion_matrix": confusion_matrix(gold, predicted, labels=LABELS).tolist(),
    }


def to_markdown(report: dict[str, Any]) -> str:
    """Dựng bảng Markdown từ kết quả đánh giá."""
    lines = [
        f"# Đánh giá `{report['model']}`",
        "",
        f"Dữ liệu: `{report['data']}` ({report['n_samples']} mẫu)",
        "",
        f"- Accuracy: **{report['accuracy']:.4f}**",
        f"- Macro-F1: **{report['macro_f1']:.4f}**",
        "",
        "| Lớp | Precision | Recall | F1 | Số mẫu |",
        "|---|---|---|---|---|",
    ]
    for label, m in report["per_class"].items():
        lines.append(
            f"| {label} | {m['precision']:.4f} | {m['recall']:.4f} "
            f"| {m['f1']:.4f} | {m['support']} |"
        )
    lines += [
        "",
        "## Ma trận nhầm lẫn (hàng = thật, cột = dự đoán)",
        "",
        "| | " + " | ".join(report["labels"]) + " |",
        "|---" * (len(report["labels"]) + 1) + "|",
    ]
    for label, row in zip(report["labels"], report["confusion_matrix"], strict=True):
        lines.append(f"| **{label}** | " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines) + "\n"


def _positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("phải là số nguyên dương")
    return number


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--model", required=True, help="Hugging Face ID, đường dẫn, hoặc 'gemini'")
    parser.add_argument("--data", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path, help="File .json; .md được tạo kèm")
    parser.add_argument("--limit", type=_positive_int)
    parser.add_argument("--batch-size", type=_positive_int, default=16)
    args = parser.parse_args(argv)
    if args.out.suffix != ".json":
        parser.error("--out phải có đuôi .json")

    frame = load_data(args.data, args.limit)
    if args.model == "gemini":
        model_name = get_settings().gemini_model
        predicted = predict_gemini(frame)
    else:
        model_name = args.model
        predicted = predict_hf(args.model, frame, args.batch_size)

    report = {
        "model": model_name,
        "data": str(args.data),
        "limit": args.limit,
        "n_samples": len(frame),
        **compute_metrics(frame["label"].tolist(), predicted),
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.out.with_suffix(".md").write_text(to_markdown(report), encoding="utf-8")
    print(f"Accuracy {report['accuracy']:.4f} | Macro-F1 {report['macro_f1']:.4f} → {args.out}")


if __name__ == "__main__":
    main()
