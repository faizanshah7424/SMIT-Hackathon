/**
 * API service layer — communicates with the FastAPI backend.
 * Centralizes all backend calls for clean reuse.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

// ─── Types ──────────────────────────────────────────────────────────

export interface WeatherData {
  city: string
  temperature: number
  feels_like: number
  humidity: number
  description: string
  wind_speed: number
  pressure: number
  icon: string
  from_cache: boolean
  source: string
}

export interface StockDataPoint {
  timestamp: string
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface StockData {
  symbol: string
  interval: string
  data: StockDataPoint[]
  from_cache: boolean
  source: string // "alphavantage" | "yahoo" | "cache"
}

/** Human-readable label for the data source */
export function sourceLabel(source: string): string {
  const labels: Record<string, string> = {
    alphavantage: "Alpha Vantage",
    yahoo: "Yahoo Finance",
    cache: "Cached",
    openweathermap: "OpenWeatherMap",
  }
  return labels[source] || source
}

/** Color for the source badge */
export function sourceColor(source: string): string {
  if (source.includes("yahoo")) return "bg-emerald-500/10 text-emerald-600 border-emerald-500/20"
  if (source.includes("alphavantage")) return "bg-blue-500/10 text-blue-600 border-blue-500/20"
  if (source.includes("cache")) return "bg-amber-500/10 text-amber-600 border-amber-500/20"
  if (source.includes("openweather")) return "bg-sky-500/10 text-sky-600 border-sky-500/20"
  return "bg-gray-500/10 text-gray-600 border-gray-500/20"
}

// ─── API Calls ──────────────────────────────────────────────────────

/**
 * Fetch weather data for a given city.
 */
export async function fetchWeather(city: string): Promise<WeatherData> {
  const res = await fetch(`${API_BASE}/api/weather?city=${encodeURIComponent(city)}`)

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Failed to fetch weather data" }))
    throw new Error(error.detail || "Failed to fetch weather data")
  }

  return res.json()
}

/**
 * Fetch stock data for a given symbol and interval.
 */
export async function fetchStock(
  symbol: string,
  interval: string
): Promise<StockData> {
  const res = await fetch(
    `${API_BASE}/api/stock?symbol=${encodeURIComponent(symbol)}&interval=${encodeURIComponent(interval)}`
  )

  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: "Failed to fetch stock data" }))
    throw new Error(error.detail || "Failed to fetch stock data")
  }

  return res.json()
}
