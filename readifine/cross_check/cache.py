"""Bộ nhớ đệm (cache) trên đĩa theo URL / nội dung bài báo và lịch sử phân tích gần đây."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any
from urllib.parse import urlparse, urlunparse

from pydantic import BaseModel, TypeAdapter

from readifine.schemas import Article

DEFAULT_CACHE_DIR = Path(".cache/readifine")
DEFAULT_TTL_SECONDS = 24 * 3600
MAX_HISTORY_ITEMS = 20


def normalize_url(url: str) -> str:
    """Chuẩn hóa URL (bỏ fragment và khoảng trắng thừa) để tạo khóa cache ổn định."""
    parsed = urlparse(url.strip())
    cleaned = parsed._replace(
        scheme=parsed.scheme.lower(),
        netloc=parsed.netloc.lower(),
        fragment="",
    )
    return urlunparse(cleaned)


def article_cache_key(article: Article) -> str:
    """Sinh mã băm SHA-256 đại diện cho một bài báo (ưu tiên URL chuẩn hóa + nội dung)."""
    if article.url:
        raw = f"url:{normalize_url(article.url)}|len:{len(article.text)}"
    else:
        raw = f"text:{article.title.strip()}\n{article.text.strip()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


def _entry_path(namespace: str, key: str, sig: str, cache_dir: Path) -> Path:
    sig_hash = hashlib.sha256(sig.encode("utf-8")).hexdigest()[:12]
    return cache_dir / namespace / f"{key}_{sig_hash}.json"


def load_cached[T](
    namespace: str,
    key: str,
    model_type: type[T] | Any,
    signature: str = "v1",
    ttl_seconds: int = DEFAULT_TTL_SECONDS,
    cache_dir: Path = DEFAULT_CACHE_DIR,
) -> T | None:
    """Đọc đối tượng Pydantic (hoặc list[BaseModel]) từ cache nếu còn hạn."""
    path = _entry_path(namespace, key, signature, cache_dir)
    if not path.exists():
        return None
    try:
        envelope = json.loads(path.read_text(encoding="utf-8"))
        created_at = float(envelope.get("created_at", 0))
        if ttl_seconds > 0 and (time.time() - created_at) > ttl_seconds:
            return None
        adapter = TypeAdapter(model_type)
        return adapter.validate_python(envelope["payload"])
    except Exception:  # noqa: BLE001
        return None


def save_cached(
    namespace: str,
    key: str,
    payload: BaseModel | list[Any],
    signature: str = "v1",
    cache_dir: Path = DEFAULT_CACHE_DIR,
) -> None:
    """Ghi đối tượng Pydantic (hoặc list[BaseModel]) xuống đĩa dạng JSON."""
    path = _entry_path(namespace, key, signature, cache_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    adapter = TypeAdapter(type(payload))
    serializable = adapter.dump_python(payload, mode="json")
    envelope = {
        "created_at": time.time(),
        "signature": signature,
        "payload": serializable,
    }
    path.write_text(json.dumps(envelope, ensure_ascii=False, indent=2), encoding="utf-8")


def record_history(
    article: Article,
    credibility_score: float | None = None,
    verdicts_count: int = 0,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    verdict_counts: dict[str, int] | None = None,
) -> None:
    """Lưu bài báo vừa phân tích vào danh sách lịch sử gần đây (tối đa MAX_HISTORY_ITEMS).

    `verdict_counts` là số nhận định theo từng phán định của Luồng 2 (dùng để tô màu lịch sử).
    Khi lần mở này không chạy Luồng 2 (`None`), kết quả đối chiếu đã lưu trước đó được giữ lại.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    hist_path = cache_dir / "history.json"
    items: list[dict[str, Any]] = []
    if hist_path.exists():
        try:
            items = json.loads(hist_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            items = []

    key = article_cache_key(article)
    previous = next((it for it in items if it.get("key") == key), {})
    if verdict_counts is None and not verdicts_count:
        verdict_counts = previous.get("verdict_counts")
        verdicts_count = previous.get("verdicts_count", 0)
    items = [it for it in items if it.get("key") != key]
    items.insert(
        0,
        {
            "key": key,
            "title": article.title[:140],
            "url": article.url,
            "source": article.source,
            "timestamp": time.strftime("%Y-%m-%d %H:%M"),
            "credibility_score": credibility_score,
            "verdicts_count": verdicts_count,
            "verdict_counts": verdict_counts,
            "article": article.model_dump(mode="json"),
        },
    )
    items = items[:MAX_HISTORY_ITEMS]
    hist_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def load_history(cache_dir: Path = DEFAULT_CACHE_DIR) -> list[dict[str, Any]]:
    """Đọc danh sách lịch sử các bài đã phân tích gần đây."""
    hist_path = cache_dir / "history.json"
    if not hist_path.exists():
        return []
    try:
        data = json.loads(hist_path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:  # noqa: BLE001
        return []
