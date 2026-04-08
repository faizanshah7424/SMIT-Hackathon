# 🚀 DataPulse — Weather & Stock Dashboard

> A modern, full-stack web application for real-time weather and stock market data visualization.  
> **Built for Hackathons. Designed for Impact. Engineered for Reliability.**

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Detailed Setup](#detailed-setup)
- [API Endpoints](#api-endpoints)
- [Data Source Strategy](#data-source-strategy)
- [Caching System](#caching-system)
- [Architecture](#architecture)
- [Troubleshooting](#troubleshooting)
- [Hackathon Highlights](#hackathon-highlights)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌤️ **Weather Dashboard** | Real-time weather for any city — temperature, humidity, wind, pressure |
| 📈 **Stock Dashboard** | Intraday stock data with 5 interval options (1m–60m) |
| 🔄 **Dual-API Fallback** | Alpha Vantage → Yahoo Finance auto-failover (zero downtime) |
| 🔁 **Retry Logic** | 3 retries with exponential backoff (2s → 4s → 8s) |
| 💾 **Smart Caching** | TTL-based cache (10 min) with automatic expiration & cleanup |
| 🏷️ **Source Badges** | Color-coded badges show exactly where data came from |
| 🎨 **Dark/Light Mode** | Seamless theme toggle, persisted to localStorage |
| 📊 **Interactive Charts** | Recharts area charts — price movement + volume distribution |
| 🔔 **Toast Notifications** | Real-time feedback with data source & status info |
| 📱 **Fully Responsive** | Mobile-first — works on phones, tablets, and desktops |
| ⚡ **Loading States** | Animated spinners during every data fetch |
| 🛡️ **Error Handling** | Graceful fallbacks — never shows a blank or broken screen |
| 🔍 **Cache Management** | View cache status, clear entries, auto-cleanup via API |

---

## 🛠️ Tech Stack

### Frontend
| Technology | Purpose |
|---|---|
| **Next.js 16** | App Router, React Server Components, production builds |
| **TypeScript** | Full type safety across components and API responses |
| **Tailwind CSS** | Utility-first styling with custom theme variables |
| **Recharts** | Composable SVG charts — AreaChart with gradients |
| **Lucide React** | Consistent, lightweight icon set |
| **Sonner** | Toast notification system |

### Backend
| Technology | Purpose |
|---|---|
| **FastAPI** | High-performance async API with auto-generated docs |
| **Uvicorn** | ASGI server with hot reload |
| **Pydantic v2** | Request/response validation and serialization |
| **Pandas** | Time-series data transformation (reused from original) |
| **Requests** | HTTP client for external API calls |
| **yfinance** | Backup stock data source (Yahoo Finance wrapper) |

### External APIs
| API | Role | Fallback |
|---|---|---|
| **OpenWeatherMap** | Weather data | Cache |
| **Alpha Vantage** | Stock data (primary) | Yahoo Finance → Cache |
| **Yahoo Finance** | Stock data (backup) | Cache |

---

## 📁 Project Structure

```
data-analysis/
│
├── backend/                        # FastAPI Backend (NEW)
│   ├── main.py                     # API routes, business logic, Pydantic models
│   └── requirements.txt            # Python dependencies (includes yfinance)
│
├── frontend/                       # Next.js Frontend (NEW)
│   ├── app/
│   │   ├── layout.tsx              # Root layout + ThemeProvider + Toaster
│   │   ├── page.tsx                # Main dashboard with tab navigation
│   │   └── globals.css             # Theme variables, dark mode, Tailwind
│   ├── components/
│   │   ├── Header.tsx              # Sticky header with logo + theme toggle
│   │   ├── WeatherSection.tsx      # Weather form + stat cards + source badge
│   │   ├── StockSection.tsx        # Stock form + price chart + volume chart
│   │   ├── theme-provider.tsx      # Dark mode context + localStorage
│   │   └── ui/                     # Reusable UI primitives (shadcn-style)
│   │       ├── button.tsx          # Gradient buttons with variants
│   │       ├── card.tsx            # Card components with header/content
│   │       ├── input.tsx           # Styled text inputs
│   │       ├── select.tsx          # Styled dropdown selects
│   │       ├── loading-spinner.tsx # SVG spinner animation
│   │       └── toaster.tsx         # Sonner toast wrapper
│   ├── lib/
│   │   ├── api.ts                  # API service layer + source helpers
│   │   └── utils.ts                # cn() utility for Tailwind classes
│   ├── .env.local                  # NEXT_PUBLIC_API_URL
│   └── package.json
│
├── api_client/                     # [ORIGINAL — Enhanced] API clients
│   ├── weather_api.py              # OpenWeatherMap fetch (URL fixed)
│   └── finance_api.py              # Dual-API fetcher with retry + normalize
│
├── etl/                            # [ORIGINAL — Untouched] Data transformation
│   ├── weather_etl.py              # transform_weather()
│   └── finance_etl.py              # transform_stock()
│
├── cache/                          # [ORIGINAL — Enhanced] Caching system
│   ├── caching_api.py              # TTL, metadata, thread-safe, cleanup
│   └── cached_responses.json       # Persistent cache storage
│
├── analysis/                       # [ORIGINAL — Untouched] Data cleaning
│   ├── data_cleaning.py
│   └── transfomation.py
│
├── dashboard/                      # [ORIGINAL — Untouched] Matplotlib plots
│   └── ploting.py
│
└── main.py                         # [ORIGINAL — Untouched] CLI entry point
```

---

## 📦 Prerequisites

| Requirement | Minimum Version |
|---|---|
| **Python** | 3.10+ |
| **Node.js** | 18+ |
| **npm** | 9+ (bundled with Node.js) |

---

## 🚀 Quick Start

### Terminal 1 — Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

✅ API running at: **http://localhost:8000**  
📖 Auto-generated docs: **http://localhost:8000/docs**

### Terminal 2 — Frontend

```bash
cd frontend
npm install
npm run dev
```

✅ App running at: **http://localhost:3000**

---

## 📖 Detailed Setup

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies (includes yfinance for fallback)
pip install -r requirements.txt

# Start the server with hot reload
python main.py
```

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Or build for production
npm run build
npm run start
```

### Environment Variables

**Frontend** (`.env.local`):

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Change this if your backend runs on a different port or host.

**Backend** (API keys are in `api_client/` files):

For production, move these to environment variables:

```env
OPENWEATHER_API_KEY=your_key_here
ALPHAVANTAGE_API_KEY=your_key_here
```

---

## 🔌 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/weather?city=<name>` | Fetch weather data for a city |
| `GET` | `/api/stock?symbol=<SYM>&interval=1min` | Fetch intraday stock data |
| `GET` | `/api/health` | Health check + version info |

### Cache Management

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/cache/info` | View cache entries, TTL status, expired count |
| `POST` | `/api/cache/clear?key=<optional>` | Clear all cache or a specific entry |

### Query Parameters

**Weather:**

| Param | Type | Required | Example |
|---|---|---|---|
| `city` | string | ✅ Yes | `London`, `Tokyo`, `New York` |

**Stock:**

| Param | Type | Required | Default | Options |
|---|---|---|---|---|
| `symbol` | string | ✅ Yes | — | `AAPL`, `MSFT`, `GOOGL`, `TSLA` |
| `interval` | string | ❌ No | `1min` | `1min`, `5min`, `15min`, `30min`, `60min` |

### Response Examples

**Weather (200 OK):**

```json
{
  "city": "Tokyo",
  "temperature": 12.73,
  "feels_like": 11.7,
  "humidity": 63,
  "description": "clear sky",
  "wind_speed": 8.23,
  "pressure": 1022,
  "icon": "01n",
  "from_cache": false,
  "source": "openweathermap"
}
```

**Stock (200 OK — Yahoo Finance):**

```json
{
  "symbol": "IBM",
  "interval": "5min",
  "data": [
    {
      "timestamp": "2026-04-08T09:30:00",
      "open": 248.63,
      "high": 250.0,
      "low": 248.22,
      "close": 248.89,
      "volume": 172256
    }
  ],
  "from_cache": false,
  "source": "yahoo"
}
```

**Stock (200 OK — Cache Hit):**

```json
{
  "symbol": "IBM",
  "interval": "5min",
  "data": [ ... ],
  "from_cache": true,
  "source": "cache (yahoo)"
}
```

**Error (404 — City Not Found):**

```json
{
  "detail": "City 'Atlantis' not found. Please check the spelling."
}
```

**Error (503 — All Sources Unavailable):**

```json
{
  "detail": "Unable to fetch stock data for XYZ. All data sources are unavailable.",
  "suggestion": "Try again later or check if the market is currently open."
}
```

---

## 🔄 Data Source Strategy

### Stock Fetch Pipeline

```
┌─────────────────────────────────────────────────────────────────┐
│                     Stock Fetch Pipeline                        │
│                                                                 │
│  Step 1: Check Cache                                            │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Entry exists AND not expired (TTL < 10 min)?           │    │
│  │    ✅ YES → Serve from cache (instant, zero API cost)    │    │
│  │    ❌ NO  → Proceed to Step 2                           │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  Step 2: Alpha Vantage (Primary API)                            │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Attempt 1 → wait 2s                                    │    │
│  │  Attempt 2 → wait 4s                                    │    │
│  │  Attempt 3 → wait 8s                                    │    │
│  │    ✅ Success → Cache + Return (source: "alphavantage")  │    │
│  │    ❌ Failed  → Proceed to Step 3                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  Step 3: Yahoo Finance (Fallback via yfinance)                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Fetch intraday data → Normalize to AV format           │    │
│  │    ✅ Success → Cache + Return (source: "yahoo")         │    │
│  │    ❌ Failed  → Proceed to Step 4                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
│  Step 4: Stale Cache Fallback                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │  Any cached entry exists (even expired)?                │    │
│  │    ✅ YES → Serve stale with warning (source: "cache")   │    │
│  │    ❌ NO  → Return 503 with suggestion                  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Data Source Indicators

Every response includes a `source` field so you know exactly where data came from:

| Source Value | Meaning | Badge Color |
|---|---|---|
| `"openweathermap"` | Live from OpenWeatherMap | 🔵 Blue |
| `"alphavantage"` | Live from Alpha Vantage | 🔵 Blue |
| `"yahoo"` | Live from Yahoo Finance (fallback) | 🟢 Green |
| `"cache (yahoo)"` | Cached Yahoo Finance data | 🟡 Amber |
| `"cache (alphavantage)"` | Cached Alpha Vantage data | 🟡 Amber |
| `"cache"` | Cached data (source unknown) | 🟡 Amber |

### Why Yahoo Finance as Fallback?

| Criteria | Alpha Vantage | Yahoo Finance |
|---|---|---|
| **Free Tier Limit** | 25 req/day, 5 req/min | No strict limits |
| **Reliability** | Frequently rate-limited | Highly reliable |
| **Data Quality** | Good | Excellent (real market data) |
| **Intraday Data** | Yes (1min–60min) | Yes (1m–60m) |
| **Authentication** | API key required | No key needed |

The response from Yahoo Finance is **normalized** to match Alpha Vantage's exact JSON structure, so the existing `transform_stock()` ETL function works **without any modifications**.

---

## 💾 Caching System

### Enhanced Cache Features

| Feature | Details |
|---|---|
| **TTL (Time-To-Live)** | 10 minutes (600 seconds) default |
| **Timestamps** | `cached_at` and `expires_at` tracked per entry |
| **Source Metadata** | Each entry records its original data source |
| **Thread Safety** | File-level locking for concurrent requests |
| **Auto-Cleanup** | Expired entries removed on `/api/cache/info` call |
| **Graceful Degradation** | Corrupted cache file → starts fresh (no crash) |

### Cache Entry Format

```json
{
  "stock_IBM_5min": {
    "data": {
      "Time Series (5min)": { ... },
      "Meta Data": { ... }
    },
    "source": "yahoo",
    "cached_at": 1775657503.27,
    "expires_at": 1775658103.27,
    "ttl_seconds": 600
  }
}
```

### Cache API Usage

```bash
# View cache status
curl http://localhost:8000/api/cache/info

# Clear all cached data
curl -X POST http://localhost:8000/api/cache/clear

# Clear a specific cache entry
curl -X POST "http://localhost:8000/api/cache/clear?key=stock_IBM_5min"
```

---

## 🏗️ Architecture

### System Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     Frontend (Next.js 16)                       │
│                                                                 │
│  ┌───────────────┐   ┌───────────────┐   ┌──────────────────┐   │
│  │   Weather     │   │    Stock      │   │  Theme Provider  │   │
│  │   Section     │   │   Section     │   │  + Sonner Toast  │   │
│  └───────┬───────┘   └───────┬───────┘   └──────────────────┘   │
│          │                   │                                    │
│          └─────────┬─────────┘                                    │
│                    ▼                                              │
│            ┌───────────────┐                                      │
│            │  API Service  │  lib/api.ts                          │
│            │  + Helpers    │  sourceLabel() / sourceColor()       │
│            └───────┬───────┘                                      │
└────────────────────┼──────────────────────────────────────────────┘
                     │  HTTP / CORS
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Backend (FastAPI)                            │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                  API Routes (main.py)                    │    │
│  │  GET /api/weather   GET /api/stock   GET /api/cache     │    │
│  └───┬──────────────┬──────────────────┬───────────────────┘    │
│      │              │                  │                         │
│      ▼              ▼                  ▼                         │
│  ┌──────────┐  ┌─────────────────┐  ┌──────────────────────┐    │
│  │ Weather  │  │  Stock Fetcher  │  │  Enhanced Cache       │    │
│  │ ETL      │  │  (Dual-API)     │  │  ┌────────────────┐   │    │
│  └────┬─────┘  │  ┌───────────┐  │  │  • TTL: 10 min  │   │    │
│       │        │  │Alpha      │  │  │  • Timestamps   │   │    │
│       ▼        │  │Vantage    │  │  │  • Metadata     │   │    │
│  ┌───────────┐ │  │+ 3x Retry │  │  │  • Thread-safe  │   │    │
│  │OpenWeather│ │  ├───────────┤  │  │  • Auto-cleanup │   │    │
│  │Map API    │ │  │Yahoo      │  │  └────────┬───────┘   │    │
│  └───────────┘ │  │Finance    │  │           │           │    │
│                │  │(fallback) │  │           ▼           │    │
│                │  └───────────┘  │  ┌──────────────────┐ │    │
│                └─────────────────┘  │cached_responses  │ │    │
│                                     │.json             │ │    │
│                                     └──────────────────┘ │    │
└─────────────────────────────────────────────────────────────┘
```

### Request Flow (Stock Example)

```
User clicks "Fetch Data" for TSLA
         │
         ▼
Frontend: POST → /api/stock?symbol=TSLA&interval=5min
         │
         ▼
Backend: Check cache → Miss (first request)
         │
         ▼
Backend: fetch_stock("TSLA", "5min")
         ├── Alpha Vantage: 3 retries (2s, 4s, 8s) → Failed (404/rate limit)
         └── Yahoo Finance: Success (11 data points)
              │
              ▼
Backend: Normalize Yahoo data → Alpha Vantage format
         │
         ▼
Backend: Save to cache (TTL: 10 min, source: "yahoo")
         │
         ▼
Backend: Return JSON → Frontend
         │
         ▼
Frontend: Render chart + show toast: "Source: Yahoo Finance"

── Second request for TSLA ──

Backend: Check cache → Hit (not expired)
         │
         ▼
Backend: Return cached data → Frontend (instant, no API call)
         │
         ▼
Frontend: Render chart + show toast: "Source: Cache (Yahoo Finance)"
```

---

## 🎨 UI Features

### Dark Mode
- **Toggle:** Sun/moon icon in the top-right header
- **Persistence:** Saved to `localStorage` — remembers your preference
- **Default:** Dark theme for that sleek dashboard look
- **Coverage:** Every component — cards, inputs, charts, toasts — adapts

### Responsive Design

| Screen | Behavior |
|---|---|
| **Desktop (1024px+)** | Full-width cards, 4-column stat grids, side-by-side form inputs |
| **Tablet (640–1024px)** | 2-column stat grids, adjusted spacing |
| **Mobile (<640px)** | Stacked form inputs, single-column stats, full-width charts |

### Toast Notifications

| Type | Trigger | Appearance |
|---|---|---|
| ✅ **Success** | Data fetched successfully | Green border + source description |
| ⚠️ **Warning** | Empty results / no data | Yellow border + actionable message |
| ❌ **Error** | API failure / invalid input | Red border + suggestion text |

### Source Badges

Every data card shows a color-coded badge so you always know:
- **Where** the data came from
- **Whether** it's live or cached
- **How reliable** the source is

---

## 🐛 Troubleshooting

### Stock API Returns "Unable to fetch"

**Cause:** Both Alpha Vantage and Yahoo Finance failed simultaneously (extremely rare).

**Fix:**
1. Check if the stock symbol is valid (e.g., `AAPL`, not `APPLE`)
2. Verify your internet connection
3. Check if the market is open (Yahoo Finance returns no data when markets are closed)
4. Try a different interval (e.g., `5min` instead of `1min`)

### Weather API Returns "City not found"

**Cause:** OpenWeatherMap couldn't match the city name.

**Fix:**
1. Use the English name (e.g., `Mumbai` not `मुंबई`)
2. For ambiguous cities, add country code (e.g., `London,UK` or `London,CA`)
3. Check spelling

### Frontend Shows CORS Error

**Cause:** Backend isn't running or CORS middleware isn't configured.

**Fix:**
1. Ensure backend is running on `http://localhost:8000`
2. Check `backend/main.py` has CORS middleware for `http://localhost:3000`
3. Verify `NEXT_PUBLIC_API_URL` in `.env.local` matches your backend URL

### Charts Don't Render

**Cause:** No data points returned from API.

**Fix:**
1. Check the API response in browser DevTools → Network tab
2. Verify the symbol is valid and market is open
3. Check backend logs for Yahoo Finance errors

### Backend Won't Start

**Cause:** Missing Python dependencies.

**Fix:**
```bash
cd backend
pip install -r requirements.txt
```

---

## 🏆 Hackathon Highlights

| # | Achievement | Details |
|---|---|---|
| 1 | **Zero Breaking Changes** | Original `main.py` CLI still works independently |
| 2 | **Reused All Existing Code** | ETL, caching, API clients — all preserved and enhanced |
| 3 | **Production-Grade Resilience** | 4-layer fallback: Cache → AV (3x retry) → Yahoo → Stale Cache |
| 4 | **Type-Safe End-to-End** | TypeScript frontend + Pydantic backend = no runtime surprises |
| 5 | **Beautiful UI** | Gradient cards, smooth animations, glassmorphism header |
| 6 | **Smart Caching** | TTL-based with metadata — never serves stale data unknowingly |
| 7 | **Source Transparency** | Every response tells you exactly where the data came from |
| 8 | **Auto-Generated API Docs** | FastAPI Swagger UI at `/docs` — zero extra code needed |
| 9 | **Responsive Everywhere** | Mobile-first design that looks great on any device |
| 10 | **Comprehensive Logging** | Every step logged with `[Primary]`, `[Retry]`, `[Fallback]`, `[Cache]` tags |

---

## 📝 Notes

- **API Keys** are embedded in `api_client/` files. For production, move them to environment variables or a `.env` file.
- **Alpha Vantage** free tier: ~25 requests/day. The dual-API system means you'll rarely hit this limit.
- **Yahoo Finance** via `yfinance` has no official API key requirement and is highly reliable for intraday data.
- **Cache TTL** is set to 10 minutes by default. Adjust `DEFAULT_TTL_SECONDS` in `cache/caching_api.py` to change.
- **Market Hours:** Yahoo Finance only returns intraday data during US market hours (9:30 AM – 4:00 PM ET). Outside these hours, you'll get cached or empty results.

---

## 🤝 Contributing

This is a hackathon project built for speed and impact. Feel free to fork, experiment, and iterate!

### Suggested Improvements
- [ ] Add more stock intervals (daily, weekly, monthly)
- [ ] Implement WebSocket for real-time price updates
- [ ] Add city autocomplete for weather search
- [ ] Export charts as PNG/PDF
- [ ] Add user authentication for personalized dashboards
- [ ] Deploy to Vercel (frontend) + Render/Railway (backend)

---

**Built with ❤️ using Next.js 16 + FastAPI + Yahoo Finance Fallback**
