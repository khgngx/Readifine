"""Tải trước các model Hugging Face về cache local để lần chạy app đầu tiên nhanh hơn."""

import time

from transformers import (
    AutoModelForSequenceClassification,
    AutoModelForTokenClassification,
    AutoTokenizer,
)

from readifine.config import get_settings


def _download_model(label: str, model_name: str, model_cls) -> None:
    print(f"[{label}] Đang tải: {model_name} ...")
    t0 = time.perf_counter()
    AutoTokenizer.from_pretrained(model_name)
    model_cls.from_pretrained(model_name)
    elapsed = time.perf_counter() - t0
    print(f"[{label}] Hoàn tất trong {elapsed:.1f}s")


def main() -> None:
    settings = get_settings()
    _download_model("NLI", settings.nli_model, AutoModelForSequenceClassification)
    _download_model("NER", settings.ner_model, AutoModelForTokenClassification)
    print("Đã tải xong toàn bộ model vào cache Hugging Face.")


if __name__ == "__main__":
    main()
