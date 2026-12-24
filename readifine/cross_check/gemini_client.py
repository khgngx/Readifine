"""Khởi tạo client Gemini API từ thư viện google-genai."""

from functools import lru_cache

from google import genai

from readifine.config import get_settings


class MissingApiKeyError(RuntimeError):
    """Lỗi khi chưa cấu hình GEMINI_API_KEY."""


@lru_cache(maxsize=1)
def get_client() -> genai.Client:
    """Trả về Gemini Client đã cấu hình API key."""
    api_key = get_settings().gemini_api_key
    if not api_key:
        raise MissingApiKeyError(
            "Thiếu GEMINI_API_KEY. Hãy copy `.env.example` thành `.env`, điền API key "
            "(lấy tại https://aistudio.google.com/apikey) rồi khởi động lại ứng dụng."
        )
    return genai.Client(api_key=api_key)
