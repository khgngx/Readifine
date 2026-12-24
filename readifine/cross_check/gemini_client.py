"""Khởi tạo client Gemini API từ thư viện google-genai (có tự động chuyển model dự phòng)."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from google import genai
from google.genai import types
from google.genai.errors import APIError

from readifine.config import get_settings

FALLBACK_GEMINI_MODELS = (
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
)


class MissingApiKeyError(RuntimeError):
    """Lỗi khi chưa cấu hình GEMINI_API_KEY."""


@lru_cache(maxsize=1)
def get_client() -> genai.Client:
    """Trả về Gemini Client đã cấu hình API key và tắt retry treo lâu khi gặp 429/503."""
    api_key = get_settings().gemini_api_key
    if not api_key:
        raise MissingApiKeyError(
            "Thiếu GEMINI_API_KEY. Hãy copy `.env.example` thành `.env`, điền API key "
            "(lấy tại https://aistudio.google.com/apikey) rồi khởi động lại ứng dụng."
        )
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=25_000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )


def candidate_gemini_models() -> list[str]:
    """Danh sách model ưu tiên thử lần lượt khi model chính hết quota hoặc quá tải."""
    primary = get_settings().gemini_model
    ordered: list[str] = []
    for name in (primary, *FALLBACK_GEMINI_MODELS):
        cleaned = (name or "").strip()
        if cleaned and cleaned not in ordered:
            ordered.append(cleaned)
    return ordered


def generate_with_fallback(
    contents: str,
    config: types.GenerateContentConfig,
    models: list[str] | None = None,
) -> Any:
    """Gọi `generate_content` và chuyển ngay sang model dự phòng nếu gặp 429 / 503 / 404."""
    client = get_client()
    last_exc: Exception | None = None
    for model_name in models or candidate_gemini_models():
        try:
            return client.models.generate_content(
                model=model_name,
                contents=contents,
                config=config,
            )
        except APIError as exc:
            last_exc = exc
            if exc.code in (404, 429, 500, 502, 503, 504):
                continue
            raise
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Không có model Gemini khả dụng để gọi API.")
