"""
Enhanced caching system with:
  - Timestamp tracking per cache entry
  - Configurable cache expiration (TTL)
  - Metadata (source, fetch time, expiry)
  - Thread-safe file operations
  - Graceful degradation on corruption
"""

import json
import os
import time
import threading
from typing import Any, Optional

# ─── Config ─────────────────────────────────────────────────────────
CACHE_FILE = os.path.join(os.path.dirname(__file__), "cached_responses.json")
DEFAULT_TTL_SECONDS = 600  # 10 minutes default cache validity

# Lock for thread-safe cache operations
_cache_lock = threading.Lock()


# ─── Internal Helpers ───────────────────────────────────────────────

def _read_cache_file() -> dict:
    """
    Safely read the cache file.
    Returns empty dict on any error (missing file, corruption, etc.)
    """
    if not os.path.exists(CACHE_FILE):
        return {}
    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
    except (json.JSONDecodeError, IOError, OSError):
        # File corrupted — start fresh
        pass
    return {}


def _write_cache_file(data: dict) -> None:
    """
    Safely write the cache file with directory creation.
    Thread-safe via file lock.
    """
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def _make_entry(data: Any, source: str = "unknown") -> dict:
    """
    Wrap data in a structured cache entry with metadata.

    Format:
    {
        "data": <original response>,
        "source": "alphavantage" | "yahoo" | "unknown",
        "cached_at": <unix timestamp>,
        "expires_at": <unix timestamp>,
        "ttl_seconds": 600
    }
    """
    now = time.time()
    return {
        "data": data,
        "source": source,
        "cached_at": now,
        "expires_at": now + DEFAULT_TTL_SECONDS,
        "ttl_seconds": DEFAULT_TTL_SECONDS,
    }


def _is_expired(entry: dict) -> bool:
    """Check if a cache entry has expired."""
    if not isinstance(entry, dict):
        return True  # Legacy entry without metadata
    expires_at = entry.get("expires_at", 0)
    return time.time() > expires_at


def _extract_data(entry: Any) -> Any:
    """
    Extract the actual data from a cache entry.
    Handles both new (wrapped) and legacy (raw) formats.
    """
    if isinstance(entry, dict) and "data" in entry:
        return entry["data"]
    return entry  # Legacy: stored raw


def _extract_source(entry: dict) -> str:
    """Extract source info from cache entry."""
    if isinstance(entry, dict) and "source" in entry:
        return entry["source"]
    return "unknown"


# ─── Public API ─────────────────────────────────────────────────────

def load_all_cache() -> dict:
    """
    Load all cached data (data values only, not metadata wrappers).
    Returns flat dict with raw data for backward compatibility.
    """
    raw = _read_cache_file()
    result = {}
    for key, entry in raw.items():
        result[key] = _extract_data(entry)
    return result


def load_cache(key: str) -> Optional[Any]:
    """
    Load cached data by key.
    Returns None if:
      - Key doesn't exist
      - Entry has expired
      - Cache file is corrupted
    """
    with _cache_lock:
        raw_cache = _read_cache_file()

    entry = raw_cache.get(key)
    if entry is None:
        return None

    # Check expiration
    if _is_expired(entry):
        print(f"[Cache] Entry expired for key '{key}' — clearing stale data")
        # Clean up expired entry
        with _cache_lock:
            cache = _read_cache_file()
            cache.pop(key, None)
            _write_cache_file(cache)
        return None

    return _extract_data(entry)


def save_cache(key: str, data: Any, source: str = "unknown", ttl: Optional[int] = None) -> None:
    """
    Save data to cache with metadata.

    Args:
        key: Cache key (e.g., "stock_IBM_1min")
        data: The response data to cache
        source: Data source ("alphavantage", "yahoo", "weather_api")
        ttl: Time-to-live in seconds (uses DEFAULT_TTL_SECONDS if not specified)
    """
    entry = _make_entry(data, source)
    if ttl is not None:
        entry["ttl_seconds"] = ttl
        entry["expires_at"] = time.time() + ttl

    with _cache_lock:
        cache = _read_cache_file()
        cache[key] = entry
        _write_cache_file(cache)

    print(f"[Cache] Saved '{key}' from source='{source}' (TTL={entry['ttl_seconds']}s)")


def get_cache_info(key: str) -> Optional[dict]:
    """
    Get metadata about a cached entry without loading the data.
    Returns dict with: source, cached_at, expires_at, is_expired, ttl_seconds
    """
    with _cache_lock:
        raw_cache = _read_cache_file()

    entry = raw_cache.get(key)
    if entry is None:
        return None

    expired = _is_expired(entry)
    return {
        "source": _extract_source(entry),
        "cached_at": entry.get("cached_at"),
        "expires_at": entry.get("expires_at"),
        "is_expired": expired,
        "ttl_seconds": entry.get("ttl_seconds", DEFAULT_TTL_SECONDS),
    }


def clear_cache(key: Optional[str] = None) -> None:
    """
    Clear cache.
    If key is provided, clear only that entry.
    Otherwise, clear all cached data.
    """
    with _cache_lock:
        if key:
            cache = _read_cache_file()
            cache.pop(key, None)
            _write_cache_file(cache)
            print(f"[Cache] Cleared entry '{key}'")
        else:
            _write_cache_file({})
            print("[Cache] Cleared all cached data")


def cleanup_expired() -> int:
    """
    Remove all expired entries from cache.
    Returns the number of entries removed.
    """
    with _cache_lock:
        cache = _read_cache_file()
        before = len(cache)
        cache = {k: v for k, v in cache.items() if not _is_expired(v)}
        after = len(cache)
        _write_cache_file(cache)

    removed = before - after
    if removed > 0:
        print(f"[Cache] Cleaned up {removed} expired entries")
    return removed
