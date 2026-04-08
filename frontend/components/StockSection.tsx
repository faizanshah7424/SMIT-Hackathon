"use client"

import { useState } from "react"
import { toast } from "sonner"
import { fetchStock, type StockData, sourceLabel, sourceColor } from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select } from "@/components/ui/select"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { LoadingSpinner } from "@/components/ui/loading-spinner"
import {
  TrendingUp,
  TrendingDown,
  BarChart3,
  Clock,
  AlertCircle,
  ArrowUpRight,
  ArrowDownRight,
} from "lucide-react"
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts"

export function StockSection() {
  const [symbol, setSymbol] = useState("")
  const [interval, setInterval] = useState("1min")
  const [stockData, setStockData] = useState<StockData | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleFetch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!symbol.trim()) {
      toast.error("Please enter a stock symbol")
      return
    }

    setLoading(true)
    setError(null)
    setStockData(null)

    try {
      const data = await fetchStock(symbol.trim().toUpperCase(), interval)
      if (data.data.length === 0) {
        toast.warning("No stock data available for this symbol")
        setError("No data points returned. Try a different symbol or interval.")
      } else {
        setStockData(data)
        if (data.from_cache) {
          toast.success(`Stock data loaded from cache for ${data.symbol}`, {
            description: `Source: ${sourceLabel(data.source)}`,
          })
        } else {
          toast.success(`Stock data fetched for ${data.symbol}`, {
            description: `Source: ${sourceLabel(data.source)}`,
          })
        }
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error"
      setError(message)
      toast.error(message)
    } finally {
      setLoading(false)
    }
  }

  // Calculate price change
  const getPriceChange = () => {
    if (!stockData || stockData.data.length < 2) return null
    const first = stockData.data[0].close
    const last = stockData.data[stockData.data.length - 1].close
    const change = last - first
    const changePercent = ((change / first) * 100).toFixed(2)
    return {
      change: change.toFixed(2),
      changePercent,
      isPositive: change >= 0,
    }
  }

  // Format timestamp for chart
  const formatTime = (timestamp: string) => {
    const date = new Date(timestamp)
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
  }

  const change = getPriceChange()

  return (
    <div className="space-y-6">
      {/* Input Card */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <BarChart3 className="h-5 w-5 text-emerald-500" />
            Stock Dashboard
          </CardTitle>
          <CardDescription>
            Enter a stock symbol and select an interval
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleFetch} className="flex flex-col gap-3 sm:flex-row">
            <div className="relative flex-1">
              <TrendingUp className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--muted-foreground)]" />
              <Input
                type="text"
                placeholder="e.g. AAPL, MSFT, GOOGL..."
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
                className="pl-10 uppercase"
                disabled={loading}
              />
            </div>
            <div className="relative sm:w-40">
              <Clock className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--muted-foreground)]" />
              <Select
                value={interval}
                onChange={(e) => setInterval(e.target.value)}
                className="pl-10"
                disabled={loading}
              >
                <option value="1min">1 min</option>
                <option value="5min">5 min</option>
                <option value="15min">15 min</option>
                <option value="30min">30 min</option>
                <option value="60min">60 min</option>
              </Select>
            </div>
            <Button type="submit" disabled={loading}>
              {loading ? (
                <>
                  <LoadingSpinner />
                  Fetching...
                </>
              ) : (
                "Fetch Data"
              )}
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* Error State */}
      {error && (
        <Card className="border-red-500/30 bg-red-500/5">
          <CardContent className="flex items-center gap-3 pt-6">
            <AlertCircle className="h-5 w-5 text-red-500" />
            <p className="text-sm text-red-500">{error}</p>
          </CardContent>
        </Card>
      )}

      {/* Stock Data Display */}
      {stockData && (
        <div className="space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500">
          {/* Summary Card */}
          <Card>
            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div>
                <h2 className="text-2xl font-bold text-[var(--foreground)]">
                  {stockData.symbol}
                </h2>
                <p className="text-sm text-[var(--muted-foreground)]">
                  Interval: {stockData.interval} • {stockData.data.length} data points
                  <span className={`ml-2 inline-flex items-center rounded-full border px-2 py-0.5 text-xs font-medium ${sourceColor(stockData.source)}`}>
                    {sourceLabel(stockData.source)}
                  </span>
                </p>
              </div>
              {change && (
                <div className="flex items-center gap-2">
                  <div
                    className={`flex items-center gap-1 rounded-lg px-3 py-2 text-sm font-semibold ${
                      change.isPositive
                        ? "bg-emerald-500/10 text-emerald-600"
                        : "bg-red-500/10 text-red-600"
                    }`}
                  >
                    {change.isPositive ? (
                      <ArrowUpRight className="h-4 w-4" />
                    ) : (
                      <ArrowDownRight className="h-4 w-4" />
                    )}
                    {change.isPositive ? "+" : ""}
                    {change.change} ({change.isPositive ? "+" : ""}
                    {change.changePercent}%)
                  </div>
                </div>
              )}
            </div>
          </Card>

          {/* Chart Card */}
          <Card>
            <CardHeader>
              <CardTitle>Price Movement</CardTitle>
              <CardDescription>
                Closing price over time ({stockData.data.length} points)
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-[350px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart
                    data={stockData.data.map((d) => ({
                      ...d,
                      time: formatTime(d.timestamp),
                    }))}
                    margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
                  >
                    <defs>
                      <linearGradient
                        id="colorClose"
                        x1="0"
                        y1="0"
                        x2="0"
                        y2="1"
                      >
                        <stop
                          offset="5%"
                          stopColor={
                            change?.isPositive ? "#10b981" : "#ef4444"
                          }
                          stopOpacity={0.3}
                        />
                        <stop
                          offset="95%"
                          stopColor={
                            change?.isPositive ? "#10b981" : "#ef4444"
                          }
                          stopOpacity={0}
                        />
                      </linearGradient>
                    </defs>
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="var(--border)"
                      vertical={false}
                    />
                    <XAxis
                      dataKey="time"
                      tick={{ fontSize: 12, fill: "var(--muted-foreground)" }}
                      tickLine={false}
                      axisLine={{ stroke: "var(--border)" }}
                      tickMargin={10}
                      interval="preserveStartEnd"
                    />
                    <YAxis
                      tick={{ fontSize: 12, fill: "var(--muted-foreground)" }}
                      tickLine={false}
                      axisLine={{ stroke: "var(--border)" }}
                      tickMargin={10}
                      domain={["auto", "auto"]}
                      tickFormatter={(value) => `$${value}`}
                    />
                    <Tooltip
                      contentStyle={{
                        background: "var(--card)",
                        border: "1px solid var(--border)",
                        borderRadius: "12px",
                        color: "var(--card-foreground)",
                        boxShadow: "0 10px 40px rgba(0,0,0,0.15)",
                      }}
                      labelStyle={{ color: "var(--muted-foreground)" }}
                      formatter={(value) => [`$${Number(value).toFixed(2)}`, "Close"]}
                    />
                    <Area
                      type="monotone"
                      dataKey="close"
                      stroke={change?.isPositive ? "#10b981" : "#ef4444"}
                      strokeWidth={2.5}
                      fill="url(#colorClose)"
                      animationDuration={800}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>

          {/* Volume Chart */}
          <Card>
            <CardHeader>
              <CardTitle>Trading Volume</CardTitle>
              <CardDescription>
                Volume distribution over time
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="h-[250px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart
                    data={stockData.data.map((d) => ({
                      ...d,
                      time: formatTime(d.timestamp),
                    }))}
                    margin={{ top: 10, right: 10, left: 0, bottom: 0 }}
                  >
                    <defs>
                      <linearGradient id="colorVol" x1="0" y1="0" x2="0" y2="1">
                        <stop
                          offset="5%"
                          stopColor="#8b5cf6"
                          stopOpacity={0.3}
                        />
                        <stop
                          offset="95%"
                          stopColor="#8b5cf6"
                          stopOpacity={0}
                        />
                      </linearGradient>
                    </defs>
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="var(--border)"
                      vertical={false}
                    />
                    <XAxis
                      dataKey="time"
                      tick={{ fontSize: 12, fill: "var(--muted-foreground)" }}
                      tickLine={false}
                      axisLine={{ stroke: "var(--border)" }}
                      tickMargin={10}
                      interval="preserveStartEnd"
                    />
                    <YAxis
                      tick={{ fontSize: 12, fill: "var(--muted-foreground)" }}
                      tickLine={false}
                      axisLine={{ stroke: "var(--border)" }}
                      tickMargin={10}
                      tickFormatter={(value) =>
                        value >= 1e6
                          ? `${(value / 1e6).toFixed(1)}M`
                          : value >= 1e3
                          ? `${(value / 1e3).toFixed(1)}K`
                          : value
                      }
                    />
                    <Tooltip
                      contentStyle={{
                        background: "var(--card)",
                        border: "1px solid var(--border)",
                        borderRadius: "12px",
                        color: "var(--card-foreground)",
                        boxShadow: "0 10px 40px rgba(0,0,0,0.15)",
                      }}
                      labelStyle={{ color: "var(--muted-foreground)" }}
                      formatter={(value) => [Number(value).toLocaleString(), "Volume"]}
                    />
                    <Area
                      type="monotone"
                      dataKey="volume"
                      stroke="#8b5cf6"
                      strokeWidth={2}
                      fill="url(#colorVol)"
                      animationDuration={800}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}
