# 🚀 DataPulse — Weather & Stock Dashboard

> A modern, full-stack web application for real-time weather and stock market data visualization.  
> **Built for Hackathons. Designed for Impact.**

---

## 📋 Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Detailed Setup](#detailed-setup)
- [API Endpoints](#api-endpoints)
- [Architecture](#architecture)
- [Screenshots](#screenshots)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🌤️ **Weather Dashboard** | Real-time weather data for any city worldwide |
| 📈 **Stock Dashboard** | Intraday stock data with multiple time intervals |
| 🔄 **Dual-API Fallback** | Alpha Vantage → Yahoo Finance auto-failover |
| 🔁 **Retry Logic** | Exponential backoff (2s → 4s → 8s) before fallback |
| 💾 **Smart Caching** | TTL-based cache (10min) with automatic cleanup |
| 🏷️ **Source Badges** | See exactly where each data point came from |
| 🎨 **Dark/Light Mode** | Seamless theme switching with persistence |
| 📊 **Interactive Charts** | Beautiful Recharts-powered area charts |
| 🔔 **Toast Notifications** | Real-time feedback with source info |
| 📱 **Fully Responsive** | Mobile-first design that works everywhere |
| ⚡ **Loading States** | Skeleton spinners during data fetches |
| 🛡️ **Error Handling** | Graceful error messages with fallback UI |

---

## 🛠️ Tech Stack

### Frontend
- **Next.js 15** — App Router, React Server Components
- **TypeScript** — Type-safe development
- **Tailwind CSS** — Utility-first styling
- **Recharts** — Composable chart library
- **Lucide React** — Beautiful icon library
- **Sonner** — Toast notifications

### Backend
- **FastAPI** — High-performance Python API
- **Uvicorn** — ASGI server
- **Pydantic** — Data validation
- **Pandas** — Data transformation (reused from original project)
- **Requests** — HTTP client (reused from original project)

### APIs
- **OpenWeatherMap** — Weather data
- **Alpha Vantage** — Stock market data

---

## 📁 Project Structure

```
data-analysis/
├── backend/                    # FastAPI Backend
│   ├── main.py                 # API routes + business logic
│   └── requirements.txt        # Python dependencies
│
├── frontend/                   # Next.js Frontend
│   ├── app/
│   │   ├── layout.tsx          # Root layout + providers
│   │   ├── page.tsx            # Main dashboard page
│   │   └── globals.css         # Global styles + theme vars
│   ├── components/
│   │   ├── Header.tsx          # App header with theme toggle
│   │   ├── WeatherSection.tsx  # Weather dashboard UI
│   │   ├── StockSection.tsx    # Stock dashboard UI
│   │   ├── theme-provider.tsx  # Dark mode context
│   │   └── ui/                 # Reusable UI primitives
│   │       ├── button.tsx
│   │       ├── card.tsx
│   │       ├── input.tsx
│   │       ├── select.tsx
│   │       ├── loading-spinner.tsx
│   │       └── toaster.tsx
│   ├── lib/
│   │   ├── api.ts              # API service layer
│   │   └── utils.ts            # Utility functions (cn)
│   ├── .env.local              # Environment variables
│   └── package.json
│
├── api_client/                 # [ORIGINAL] API clients
│   ├── weather_api.py
│   └── finance_api.py
│
├── etl/                        # [ORIGINAL] Data transformation
│   ├── weather_etl.py
│   └── finance_etl.py
│
├── cache/                      # [ORIGINAL] Caching system
│   ├── caching_api.py
│   └── cached_responses.json
│
├── analysis/                   # [ORIGINAL] Data cleaning
│   ├── data_cleaning.py
│   └── transfomation.py
│
├── dashboard/                  # [ORIGINAL] Matplotlib plots
│   └── ploting.py
│
└── main.py                     # [ORIGINAL] CLI entry point
```

---

## 📦 Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **npm** or **yarn**

---

## 🚀 Quick Start

### 1. Start the Backend (Terminal 1)

```bash
cd backend
pip install -r requirements.txt
python main.py
```

The API will be available at: **http://localhost:8000**

### 2. Start the Frontend (Terminal 2)

```bash
cd frontend
npm install
npm run dev
```

The app will be available at: **http://localhost:3000**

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

# Install dependencies
pip install -r requirements.txt

# Start the server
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
```

### Environment Variables

The frontend uses `.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

Change this if your backend runs on a different port/host.

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/weather?city=<name>` | Fetch weather data for a city |
| `GET` | `/api/stock?symbol=<SYM>&interval=1min` | Fetch intraday stock data |
| `GET` | `/api/health` | Health check |

### Query Parameters

**Weather:**
- `city` (required) — City name (e.g., `London`, `Tokyo`)

**Stock:**
- `symbol` (required) — Stock ticker (e.g., `AAPL`, `MSFT`)
- `interval` (optional, default: `1min`) — One of: `1min`, `5min`, `15min`, `30min`, `60min`

### Response Example (Weather)

```json
{
  "city": "Karachi",
  "temperature": 32.5,
  "feels_like": 35.2,
  "humidity": 65,
  "description": "scattered clouds",
  "wind_speed": 4.2,
  "pressure": 1010,
  "icon": "03d",
  "from_cache": false
}
```

### Response Example (Stock)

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

### Data Source Strategy (Stock)

```
┌─────────────────────────────────────────────────────────────┐
│                   Stock Fetch Pipeline                      │
│                                                             │
│  1. Alpha Vantage (Primary)                                 │
│     ├── Retry 1 (wait 2s)                                   │
│     ├── Retry 2 (wait 4s)                                   │
│     └── Retry 3 (wait 8s)                                   │
│          │                                                  │
│          ✗ Failed? ──→ 2. Yahoo Finance (Fallback)          │
│                          ├── Retry with yfinance             │
│                          ├── Normalize to AV format          │
│                          └── Return compatible response      │
│                               │                             │
│                               ✗ Failed? ──→ 3. Cache        │
│                                              ├── Check TTL   │
│                                              └── Serve stale │
│                                                   │         │
│                                                   ✗ Empty?   │
│                                                     ↓       │
│                                              4. Error 503   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js)                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Weather    │  │    Stock     │  │  Theme Provider  │   │
│  │  Section     │  │   Section    │  │   + Toaster      │   │
│  └──────┬───────┘  └──────┬───────┘  └──────────────────┘   │
│         │                 │                                  │
│         └────────┬────────┘                                  │
│                  ▼                                           │
│           ┌────────────┐                                     │
│           │  API Layer │  (lib/api.ts)                       │
│           │ + Source   │  sourceLabel(), sourceColor()       │
│           └──────┬─────┘                                     │
└─────────────────┼───────────────────────────────────────────┘
                  │  HTTP (CORS)
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                        Backend (FastAPI)                     │
│  ┌──────────────────────────────────────────────────────┐    │
│  │                 API Routes (main.py)                  │    │
│  │  /api/weather          /api/stock          /api/cache │    │
│  └────┬──────────────┬────────────────────────┬─────────┘    │
│       │              │                        │              │
│       ▼              ▼                        ▼              │
│  ┌─────────┐   ┌──────────────┐    ┌──────────────────┐     │
│  │ Weather │   │  Stock        │    │  Enhanced Cache  │     │
│  │  ETL    │   │  Fetcher      │    │  - TTL (10min)   │     │
│  └────┬────┘   │  (Dual-API)   │    │  - Timestamps    │     │
│       │        │  ┌──────────┐ │    │  - Metadata      │     │
│       ▼        │  │Alpha     │ │    │  - Cleanup       │     │
│  ┌────────────┐│  │Vantage   │ │    └────────┬─────────┘     │
│  │OpenWeather ││  │+ Retry 3x│ │             │               │
│  │Map API     ││  ├──────────┤ │             ▼               │
│  └────────────┘│  │Yahoo     │ │    ┌──────────────────┐     │
│                │  │Finance   │ │    │cached_responses  │     │
│                │  │(fallback)│ │    │.json             │     │
│                │  └──────────┘ │    │                  │     │
│                └───────────────┘    └──────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎨 UI Features

### Dark Mode
- Toggle via the sun/moon icon in the header
- Preference saved to `localStorage`
- Defaults to dark theme

### Responsive Design
- **Desktop:** Full-width cards with multi-column grids
- **Tablet:** Adjusted layouts with smaller gaps
- **Mobile:** Stacked forms, single-column charts

### Toast Notifications
- ✅ Success: Green toast with data source indicator
- ⚠️ Warning: Yellow for empty results
- ❌ Error: Red with descriptive messages
- 💾 Cache indicator: Badge when data comes from cache

---

## 🏆 Hackathon Highlights

1. **Reused Existing Code** — All original ETL, caching, and API logic preserved
2. **Zero Breaking Changes** — `main.py` CLI still works independently
3. **Production-Ready** — Type-safe, validated, error-handled
4. **Beautiful UI** — Modern glassmorphism, gradients, and smooth animations
5. **Smart Caching** — Graceful degradation when APIs fail

---

## 📝 Notes

- **API Keys** are embedded in the original `api_client/` files. For production, move them to environment variables.
- **Alpha Vantage** has a rate limit of ~25 requests/day on the free tier. Cached data serves as fallback.
- The **original `main.py`** CLI app remains fully functional and untouched.

---

## 🤝 Contributing

This is a hackathon project. Feel free to fork, experiment, and iterate!

---

**Built with ❤️ using Next.js + FastAPI**
