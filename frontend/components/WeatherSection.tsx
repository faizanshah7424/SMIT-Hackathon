"use client"

import { useState } from "react"
import { toast } from "sonner"
import { fetchWeather, type WeatherData, sourceLabel, sourceColor } from "@/lib/api"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card"
import { LoadingSpinner } from "@/components/ui/loading-spinner"
import {
  CloudRain,
  Thermometer,
  Droplets,
  Wind,
  Gauge,
  MapPin,
  AlertCircle,
} from "lucide-react"

export function WeatherSection() {
  const [city, setCity] = useState("")
  const [weather, setWeather] = useState<WeatherData | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleFetch = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!city.trim()) {
      toast.error("Please enter a city name")
      return
    }

    setLoading(true)
    setError(null)
    setWeather(null)

    try {
      const data = await fetchWeather(city.trim())
      setWeather(data)
      if (data.from_cache) {
        toast.success(`Weather data loaded from cache for ${data.city}`, {
          description: `Source: ${sourceLabel(data.source)}`,
        })
      } else {
        toast.success(`Weather data fetched for ${data.city}`, {
          description: `Source: ${sourceLabel(data.source)}`,
        })
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unknown error"
      setError(message)
      toast.error(message)
    } finally {
      setLoading(false)
    }
  }

  // Weather icon mapping
  const getWeatherIcon = (iconCode: string) => {
    const iconMap: Record<string, React.ReactNode> = {
      "01d": <span className="text-4xl">☀️</span>,
      "01n": <span className="text-4xl">🌙</span>,
      "02d": <span className="text-4xl">⛅</span>,
      "02n": <span className="text-4xl">☁️</span>,
      "03d": <span className="text-4xl">☁️</span>,
      "03n": <span className="text-4xl">☁️</span>,
      "04d": <span className="text-4xl">☁️</span>,
      "04n": <span className="text-4xl">☁️</span>,
      "09d": <span className="text-4xl">🌧️</span>,
      "09n": <span className="text-4xl">🌧️</span>,
      "10d": <span className="text-4xl">🌦️</span>,
      "10n": <span className="text-4xl">🌧️</span>,
      "11d": <span className="text-4xl">⛈️</span>,
      "11n": <span className="text-4xl">⛈️</span>,
      "13d": <span className="text-4xl">❄️</span>,
      "13n": <span className="text-4xl">❄️</span>,
      "50d": <span className="text-4xl">🌫️</span>,
      "50n": <span className="text-4xl">🌫️</span>,
    }
    return iconMap[iconCode] || <CloudRain className="h-10 w-10" />
  }

  return (
    <div className="space-y-6">
      {/* Input Card */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <CloudRain className="h-5 w-5 text-sky-500" />
            Weather Dashboard
          </CardTitle>
          <CardDescription>
            Enter a city name to get real-time weather data
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleFetch} className="flex gap-3">
            <div className="relative flex-1">
              <MapPin className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--muted-foreground)]" />
              <Input
                type="text"
                placeholder="e.g. London, Tokyo, New York..."
                value={city}
                onChange={(e) => setCity(e.target.value)}
                className="pl-10"
                disabled={loading}
              />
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

      {/* Weather Data Display */}
      {weather && (
        <div className="space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500">
          {/* Main Weather Card */}
          <Card className="overflow-hidden">
            <div className="bg-gradient-to-r from-sky-500 to-blue-600 px-6 py-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold text-white">
                    {weather.city}
                  </h2>
                  <p className="text-sm text-white/80 capitalize">
                    {weather.description}
                  </p>
                </div>
                <div className="flex items-center gap-4">
                  <span className={`rounded-full border px-3 py-1 text-xs font-medium backdrop-blur-sm ${sourceColor(weather.source)}`}>
                    {sourceLabel(weather.source)}
                  </span>
                  {getWeatherIcon(weather.icon)}
                </div>
              </div>
            </div>
            <CardContent className="pt-6">
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
                <StatCard
                  icon={<Thermometer className="h-5 w-5 text-red-500" />}
                  label="Temperature"
                  value={`${weather.temperature}°C`}
                />
                <StatCard
                  icon={<Thermometer className="h-5 w-5 text-orange-500" />}
                  label="Feels Like"
                  value={`${weather.feels_like}°C`}
                />
                <StatCard
                  icon={<Droplets className="h-5 w-5 text-blue-500" />}
                  label="Humidity"
                  value={`${weather.humidity}%`}
                />
                <StatCard
                  icon={<Wind className="h-5 w-5 text-teal-500" />}
                  label="Wind Speed"
                  value={`${weather.wind_speed} m/s`}
                />
                <StatCard
                  icon={<Gauge className="h-5 w-5 text-purple-500" />}
                  label="Pressure"
                  value={`${weather.pressure} hPa`}
                />
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  )
}

function StatCard({
  icon,
  label,
  value,
}: {
  icon: React.ReactNode
  label: string
  value: string
}) {
  return (
    <div className="flex flex-col gap-1 rounded-xl border border-[var(--border)] bg-[var(--background)] p-4 transition-all hover:scale-105 hover:shadow-md">
      <div className="mb-1">{icon}</div>
      <span className="text-xs text-[var(--muted-foreground)]">{label}</span>
      <span className="text-lg font-bold text-[var(--foreground)]">{value}</span>
    </div>
  )
}
