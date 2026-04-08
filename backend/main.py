"""
FastAPI Backend for Weather + Stock Dashboard
Production-grade API layer with:
  - Dual-API stock fetching (Alpha Vantage → Yahoo Finance)
  - Enhanced caching with TTL and source tracking
  - Structured error responses
  - Comprehensive logging
"""

import sys
import os
import logging

# Add parent directory to path so we can import existing modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

# Import existing modules
from api_client.weather_api import fetch_weather
from api_client.finance_api import fetch_stock
from etl.weather_etl import transform_weather
from etl.finance_etl import transform_stock
from cache.caching_api import load_cache, save_cache, get_cache_info

# ─── Logging ────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("api")

app = FastAPI(
    title="DataPulse API",
    description="Weather & Stock Dashboard Backend — Production Ready",
    version="2.0.0",
)

# CORS: Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Pydantic Models ───────────────────────────────────────────────

class WeatherResponse(BaseModel):
    city: str
    temperature: float
    feels_like: float
    humidity: int
    description: str
    wind_speed: float
    pressure: int
    icon: str
    from_cache: bool
    source: str = "openweathermap"


class StockDataPoint(BaseModel):
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: int


class StockResponse(BaseModel):
    symbol: str
    interval: str
    data: list[StockDataPoint]
    from_cache: bool
    source: str  # "alphavantage", "yahoo", or "cache"


class ErrorResponse(BaseModel):
    detail: str
    suggestion: Optional[str] = None


# ─── Weather Endpoint ──────────────────────────────────────────────

@app.get(
    "/api/weather",
    response_model=WeatherResponse,
    responses={404: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
async def get_weather(city: str = Query(..., min_length=1, description="City name")):
    """
    Fetch weather data for a given city.
    Falls back to cache if API fails.
    """
    cache_key = f"weather_{city}"
    cached = load_cache(cache_key)

    raw = fetch_weather(city)

    if raw:
        # Check if API returned an error
        if raw.get("cod") != 200 and raw.get("cod") != "200":
            if cached:
                logger.info(f"[Cache] Serving cached weather for '{city}'")
                return _build_weather_response(cached, from_cache=True, source="cache")
            raise HTTPException(
                status_code=404,
                detail=f"City '{city}' not found. Please check the spelling.",
            )
        save_cache(cache_key, raw, source="openweathermap")
        return _build_weather_response(raw, from_cache=False, source="openweathermap")
    elif cached:
        logger.info(f"[Cache] Serving cached weather for '{city}' due to API failure")
        return _build_weather_response(cached, from_cache=True, source="cache")
    else:
        raise HTTPException(
            status_code=503,
            detail="Unable to fetch weather data. Please try again later.",
        )


# ─── Stock Endpoint ────────────────────────────────────────────────

@app.get(
    "/api/stock",
    response_model=StockResponse,
    responses={400: {"model": ErrorResponse}, 503: {"model": ErrorResponse}},
)
async def get_stock(
    symbol: str = Query(..., min_length=1, max_length=10, description="Stock ticker symbol"),
    interval: str = Query("1min", pattern="^(1min|5min|15min|30min|60min)$", description="Time interval"),
):
    """
    Fetch intraday stock data with dual-API fallback.

    Strategy:
      1. Try Alpha Vantage (with built-in retries)
      2. Auto-fallback to Yahoo Finance
      3. Last resort: serve from cache
    """
    symbol = symbol.strip().upper()
    cache_key = f"stock_{symbol}_{interval}"

    # ── Check cache first (avoid unnecessary API calls) ──
    cached = load_cache(cache_key)
    if cached:
        cache_info = get_cache_info(cache_key)
        src = cache_info["source"] if cache_info else "unknown"
        logger.info(f"[Cache] Serving fresh cached stock data for '{symbol}' (source: {src})")
        return _build_stock_response(cached, symbol, interval, from_cache=True, source=f"cache ({src})")

    # ── Cache miss — fetch from APIs ──
    # fetch_stock() already handles retries + Yahoo Finance fallback internally
    raw = fetch_stock(symbol, interval)

    if raw:
        # Determine the data source
        source = raw.pop("_source", "unknown")

        # Check for error responses from the API
        if "Error Message" in raw:
            if cached:
                logger.info(f"[Cache] Serving cached stock data for '{symbol}'")
                return _build_stock_response(cached, symbol, interval, from_cache=True, source="cache")
            raise HTTPException(
                status_code=400,
                detail=raw["Error Message"],
                suggestion="Try a different symbol, interval, or wait for API rate limits to reset.",
            )

        # Valid data — cache it with source info
        save_cache(cache_key, raw, source=source)
        return _build_stock_response(raw, symbol, interval, from_cache=False, source=source)

    # All sources failed — try cache
    if cached:
        cache_info = get_cache_info(cache_key)
        src = cache_info["source"] if cache_info else "unknown"
        logger.warning(f"[Cache] Serving STALE cached data for '{symbol}' (all APIs failed)")
        return _build_stock_response(cached, symbol, interval, from_cache=True, source=f"cache ({src})")

    raise HTTPException(
        status_code=503,
        detail=f"Unable to fetch stock data for {symbol}. All data sources are unavailable.",
        suggestion="Try again later or check if the market is currently open.",
    )


# ─── Cache Info Endpoint ───────────────────────────────────────────

@app.get("/api/cache/info")
async def get_cache_status():
    """Get information about the caching system."""
    from cache.caching_api import CACHE_FILE, cleanup_expired, DEFAULT_TTL_SECONDS
    import json

    # Clean up expired entries
    removed = cleanup_expired()

    # Load current cache contents
    cache = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r") as f:
                cache = json.load(f)
        except (json.JSONDecodeError, IOError):
            pass

    entries = []
    for key, entry in cache.items():
        if isinstance(entry, dict) and "data" in entry:
            entries.append({
                "key": key,
                "source": entry.get("source", "unknown"),
                "cached_at": entry.get("cached_at"),
                "is_expired": entry.get("expires_at", 0) < __import__("time").time(),
            })

    return {
        "cache_file": CACHE_FILE,
        "default_ttl_seconds": DEFAULT_TTL_SECONDS,
        "total_entries": len(entries),
        "expired_removed": removed,
        "entries": entries,
    }


@app.post("/api/cache/clear")
async def clear_cache(key: Optional[str] = Query(None)):
    """Clear cache (all or specific key)."""
    from cache.caching_api import clear_cache as _clear
    _clear(key)
    return {"message": f"Cached cleared{' for key: ' + key if key else ''}"}


# ─── Health Check ──────────────────────────────────────────────────

@app.get("/api/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok", "service": "datapulse-api", "version": "2.0.0"}


# ─── Helper Functions ──────────────────────────────────────────────

def _build_weather_response(raw: dict, from_cache: bool, source: str) -> WeatherResponse:
    """Build a structured weather response from raw API data."""
    main = raw.get("main", {})
    weather = raw.get("weather", [{}])[0]
    wind = raw.get("wind", {})

    return WeatherResponse(
        city=raw.get("name", "Unknown"),
        temperature=main.get("temp", 0),
        feels_like=main.get("feels_like", 0),
        humidity=main.get("humidity", 0),
        description=weather.get("description", "Unknown"),
        wind_speed=wind.get("speed", 0),
        pressure=main.get("pressure", 0),
        icon=weather.get("icon", "01d"),
        from_cache=from_cache,
        source=source,
    )


def _build_stock_response(
    raw: dict, symbol: str, interval: str, from_cache: bool, source: str
) -> StockResponse:
    """Build a structured stock response from raw API data."""
    # Transform using existing ETL logic — unchanged
    df = transform_stock(raw, interval)

    data = []
    if df is not None and not df.empty:
        for timestamp, row in df.iterrows():
            data.append(
                StockDataPoint(
                    timestamp=timestamp.isoformat(),
                    open=float(row.get("Open", 0)),
                    high=float(row.get("High", 0)),
                    low=float(row.get("Low", 0)),
                    close=float(row.get("Close", 0)),
                    volume=int(row.get("Volume", 0)),
                )
            )

    return StockResponse(
        symbol=symbol,
        interval=interval,
        data=data,
        from_cache=from_cache,
        source=source,
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
