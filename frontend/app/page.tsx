"use client"

import { useState } from "react"
import { Header } from "@/components/Header"
import { WeatherSection } from "@/components/WeatherSection"
import { StockSection } from "@/components/StockSection"
import { CloudRain, BarChart3 } from "lucide-react"
import { cn } from "@/lib/utils"

type Tab = "weather" | "stock"

export default function Home() {
  const [activeTab, setActiveTab] = useState<Tab>("weather")

  const tabs: { id: Tab; label: string; icon: React.ReactNode }[] = [
    {
      id: "weather",
      label: "Weather",
      icon: <CloudRain className="h-4 w-4" />,
    },
    {
      id: "stock",
      label: "Stocks",
      icon: <BarChart3 className="h-4 w-4" />,
    },
  ]

  return (
    <div className="min-h-screen bg-[var(--background)] transition-colors duration-300">
      {/* Background gradient decoration */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -top-40 -right-40 h-80 w-80 rounded-full bg-violet-500/10 blur-3xl" />
        <div className="absolute -bottom-40 -left-40 h-80 w-80 rounded-full bg-indigo-500/10 blur-3xl" />
      </div>

      <Header />

      <main className="relative mx-auto max-w-7xl px-4 py-8 sm:px-6 sm:py-12 lg:px-8">
        {/* Page Title */}
        <div className="mb-8 text-center sm:mb-12">
          <h2 className="text-3xl font-bold tracking-tight text-[var(--foreground)] sm:text-4xl">
            Real-Time Data Dashboard
          </h2>
          <p className="mt-2 text-[var(--muted-foreground)]">
            Fetch and visualize weather & stock market data with intelligent caching
          </p>
        </div>

        {/* Tab Navigation */}
        <div className="mb-8 flex justify-center">
          <div className="inline-flex gap-1 rounded-xl border border-[var(--border)] bg-[var(--card)] p-1.5 shadow-sm">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  "flex items-center gap-2 rounded-lg px-5 py-2.5 text-sm font-medium transition-all",
                  activeTab === tab.id
                    ? "bg-gradient-to-r from-violet-600 to-indigo-600 text-white shadow-md shadow-violet-500/25"
                    : "text-[var(--muted-foreground)] hover:text-[var(--foreground)] hover:bg-[var(--accent)]"
                )}
              >
                {tab.icon}
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {/* Active Section */}
        <div className="mx-auto max-w-4xl">
          {activeTab === "weather" ? <WeatherSection /> : <StockSection />}
        </div>
      </main>

      {/* Footer */}
      <footer className="relative mt-16 border-t border-[var(--border)] bg-[var(--card)]/50 py-6">
        <div className="mx-auto max-w-7xl px-4 text-center text-sm text-[var(--muted-foreground)] sm:px-6 lg:px-8">
          Built with Next.js + FastAPI • Powered by OpenWeatherMap & Alpha Vantage
        </div>
      </footer>
    </div>
  )
}
