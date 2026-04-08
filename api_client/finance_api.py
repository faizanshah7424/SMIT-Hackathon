"""
Production-grade stock data fetcher with:
  - Exponential backoff retry logic
  - Dual-API fallback (Alpha Vantage → Yahoo Finance)
  - Normalized response format compatible with existing ETL
  - Comprehensive logging
"""

import requests
import json
import time
import logging
from typing import Optional

# ─── Logging Configuration ──────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("stock_fetcher")

# ─── Alpha Vantage Config ───────────────────────────────────────────
AV_API_KEY = "MSUNA1SQ1VUXID0Y"
AV_BASE_URL = "https://www.alphavantage.com/query"
AV_MAX_RETRIES = 3
AV_RETRY_DELAYS = [2, 4, 8]  # Exponential backoff: 2s → 4s → 8s

# ─── Yahoo Finance Config ───────────────────────────────────────────
# Maps Alpha Vantage intervals to Yahoo Finance interval format
INTERVAL_MAP = {
    "1min": "1m",
    "5min": "5m",
    "15min": "15m",
    "30min": "30m",
    "60min": "60m",
}


def fetch_stock(symbol: str, interval: str = "1min") -> Optional[dict]:
    """
    Fetch intraday stock data with retry + fallback logic.

    Strategy:
      1. Try Alpha Vantage (with retries + exponential backoff)
      2. If AV fails → try Yahoo Finance (with retries)
      3. Normalize Yahoo Finance response to match Alpha Vantage format
         so existing transform_stock() ETL works without changes.

    Returns:
        dict in Alpha Vantage format:
          {
            "Time Series (1min)": {
              "2024-01-15 09:30:00": {
                "1. open": "185.50",
                "2. high": "186.20",
                "3. low": "185.10",
                "4. close": "185.80",
                "5. volume": "1250000"
              }
            },
            "Meta Data": { ... }
          }
        or None if all sources fail.
    """
    symbol = symbol.strip().upper()

    # ── Attempt 1: Alpha Vantage ──
    logger.info(f"[Primary] Fetching {symbol} ({interval}) from Alpha Vantage...")
    data = _fetch_from_alphavantage(symbol, interval)

    if data and _is_valid_av_response(data):
        logger.info(f"[API] Alpha Vantage success — {symbol} ({interval})")
        data["_source"] = "alphavantage"
        return data

    logger.warning(f"[Primary] Alpha Vantage failed for {symbol}")

    # ── Attempt 2: Yahoo Finance (fallback) ──
    logger.info(f"[Fallback] Switching to Yahoo Finance for {symbol} ({interval})...")
    data = _fetch_from_yahoo(symbol, interval)

    if data and _is_valid_yahoo_response(data):
        logger.info(f"[Fallback] Yahoo Finance success — {symbol} ({interval})")
        data["_source"] = "yahoo"
        return data

    logger.error(f"[Error] All stock data sources failed for {symbol} ({interval})")
    return None


# ─── Alpha Vantage Fetcher ──────────────────────────────────────────

def _fetch_from_alphavantage(symbol: str, interval: str) -> Optional[dict]:
    """
    Fetch from Alpha Vantage with exponential backoff retries.

    Handles:
      - Rate limiting (HTTP 200 with error message in JSON)
      - Network errors
      - Timeouts
      - Invalid JSON
    """
    last_error = None

    for attempt in range(1, AV_MAX_RETRIES + 1):
        try:
            logger.info(f"[Retry] Alpha Vantage attempt {attempt}/{AV_MAX_RETRIES} for {symbol}")

            response = requests.get(
                AV_BASE_URL,
                params={
                    "function": "TIME_SERIES_INTRADAY",
                    "symbol": symbol,
                    "interval": interval,
                    "apikey": AV_API_KEY,
                    "outputsize": "compact",
                },
                timeout=20,
            )

            # Handle HTTP errors
            response.raise_for_status()

            # Handle non-JSON responses
            try:
                data = response.json()
            except json.JSONDecodeError:
                logger.warning(f"[Retry] Invalid JSON from Alpha Vantage (attempt {attempt})")
                last_error = "Invalid JSON response"
                _wait_before_retry(attempt)
                continue

            # Detect rate limit / informational messages
            if "Information" in data:
                msg = data["Information"]
                logger.warning(f"[RateLimit] Alpha Vantage: {msg}")
                if "API call frequency" in msg or "standard rate" in msg.lower():
                    last_error = "API rate limit reached"
                    # Don't retry on rate limit — switch to fallback faster
                    break
                _wait_before_retry(attempt)
                continue

            # Detect error messages
            if "Error Message" in data:
                logger.error(f"[Error] Alpha Vantage: {data['Error Message']}")
                # Invalid symbol — no point retrying
                return data
            if "Note" in data:
                logger.warning(f"[Note] Alpha Vantage: {data['Note']}")
                last_error = data["Note"]
                _wait_before_retry(attempt)
                continue

            # Success — has time series data
            time_series_key = f"Time Series ({interval})"
            if time_series_key in data:
                return data

            # Unknown response format
            logger.warning(f"[Retry] Unexpected AV response format (attempt {attempt})")
            last_error = "Unexpected response format"
            _wait_before_retry(attempt)
            continue

        except requests.exceptions.Timeout:
            logger.warning(f"[Timeout] Alpha Vantage timed out (attempt {attempt})")
            last_error = "Request timeout"
            _wait_before_retry(attempt)
        except requests.exceptions.ConnectionError:
            logger.warning(f"[ConnectionError] Network error (attempt {attempt})")
            last_error = "Connection error"
            _wait_before_retry(attempt)
        except requests.exceptions.HTTPError as e:
            logger.warning(f"[HTTPError] {e} (attempt {attempt})")
            last_error = str(e)
            _wait_before_retry(attempt)
        except Exception as e:
            logger.error(f"[Error] Unexpected: {e} (attempt {attempt})")
            last_error = str(e)
            _wait_before_retry(attempt)

    logger.error(f"[Error] Alpha Vantage exhausted all {AV_MAX_RETRIES} retries. Last error: {last_error}")
    return None


# ─── Yahoo Finance Fetcher ──────────────────────────────────────────

def _fetch_from_yahoo(symbol: str, interval: str) -> Optional[dict]:
    """
    Fetch from Yahoo Finance and normalize to Alpha Vantage format.

    This ensures the existing transform_stock() ETL pipeline
    works without any modifications.

    Yahoo Finance provides:
      - No rate limits (for reasonable usage)
      - Real-time intraday data
      - Reliable uptime
    """
    try:
        import yfinance as yf

        yf_interval = INTERVAL_MAP.get(interval, "1m")

        # For intraday data, use '1d' period (today's data)
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="1d", interval=yf_interval)

        if df is None or df.empty:
            logger.warning(f"[Fallback] Yahoo Finance returned no data for {symbol}")
            return {"Error Message": f"No intraday data available for {symbol}. Market may be closed."}

        # ── Normalize to Alpha Vantage format ──
        # This is the critical step: we produce the EXACT same structure
        # that Alpha Vantage returns, so transform_stock() works unchanged.
        time_series = {}

        for timestamp, row in df.iterrows():
            # Format timestamp to match AV format: "YYYY-MM-DD HH:MM:SS"
            ts_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
            time_series[ts_str] = {
                "1. open": f"{row['Open']:.4f}",
                "2. high": f"{row['High']:.4f}",
                "3. low": f"{row['Low']:.4f}",
                "4. close": f"{row['Close']:.4f}",
                "5. volume": str(int(row["Volume"])),
            }

        # Build response in AV format
        result = {
            "Meta Data": {
                "1. Information": f"Intraday (1d) {yf_interval} open, high, low, close prices and volume from Yahoo Finance",
                "2. Symbol": symbol,
                "3. Last Refreshed": list(time_series.keys())[-1] if time_series else "",
                "4. Interval": interval,
                "5. Output Size": "Compact",
                "6. Time Zone": "US/Eastern",
                "7. Data Source": "Yahoo Finance (Fallback)",
            },
            f"Time Series ({interval})": time_series,
        }

        return result

    except ImportError:
        logger.error("[Error] yfinance package not installed")
        return {"Error Message": "Backup API (yfinance) not available"}
    except Exception as e:
        logger.error(f"[Error] Yahoo Finance failed: {e}")
        return {"Error Message": f"Yahoo Finance error: {str(e)}"}


# ─── Response Validation ────────────────────────────────────────────

def _is_valid_av_response(data: dict) -> bool:
    """Check if Alpha Vantage response contains valid time series data."""
    if not data or not isinstance(data, dict):
        return False
    if "Error Message" in data:
        return False
    if "Information" in data:
        return False
    if "Note" in data:
        return False
    # Must have at least one Time Series key
    for key in data:
        if key.startswith("Time Series"):
            return True
    return False


def _is_valid_yahoo_response(data: dict) -> bool:
    """Check if normalized Yahoo Finance response is valid."""
    if not data or not isinstance(data, dict):
        return False
    if "Error Message" in data:
        return False
    # Must have at least one Time Series key
    for key in data:
        if key.startswith("Time Series"):
            return bool(data[key])  # Non-empty
    return False


# ─── Retry Helper ───────────────────────────────────────────────────

def _wait_before_retry(attempt: int) -> None:
    """Wait before retrying (exponential backoff)."""
    if attempt < len(AV_RETRY_DELAYS):
        delay = AV_RETRY_DELAYS[attempt - 1]
    else:
        delay = AV_RETRY_DELAYS[-1]
    logger.info(f"[Retry] Waiting {delay}s before next attempt...")
    time.sleep(delay)
