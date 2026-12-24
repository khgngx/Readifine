"""Cấu hình ứng dụng đọc từ biến môi trường / file .env."""

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Các thiết lập chính cho cả hai luồng phân tích."""

    gemini_api_key: str
    gemini_model: str
    nli_model: str
    ner_model: str
    reintel_model: str = ""


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Trả về cấu hình đã được cache."""
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip(),
        nli_model=os.getenv(
            "NLI_MODEL",
            "MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7",
        ).strip(),
        ner_model=os.getenv(
            "NER_MODEL",
            "NlpHUST/ner-vietnamese-electra-base",
        ).strip(),
        reintel_model=os.getenv("REINTEL_MODEL", "").strip(),
    )
