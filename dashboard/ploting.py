import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np

mpl.rcParams['figure.figsize'] = (8, 6)
mpl.rcParams['axes.facecolor'] = "#292323"
mpl.rcParams['figure.facecolor'] = "#322c2c"
mpl.rcParams['axes.edgecolor'] = "#aaaaaa"
mpl.rcParams['axes.labelcolor'] = "#e2caca"
mpl.rcParams['xtick.color'] = "#cccccc"
mpl.rcParams['ytick.color'] = "#cccccc"
mpl.rcParams['text.color'] = "#ffffff"
mpl.rcParams['font.size'] = 11
mpl.rcParams['axes.titleweight'] = "bold"



def plot_weather(df):
    if df is None or df.empty:
        print("[Error] No weather data to plot")
        return
    if "City" not in df.columns or "Temperature (°C)" not in df.columns:
        print("[Error] Missing columns in DataFrame")
        print(df)
        return

    plt.clf()

    cities = df["City"]
    temps = df["Temperature (°C)"] 

    colors = plt.cm.cool(np.linspace(0.2, 1, len(df)))

    plt.bar(cities, temps, color=colors, edgecolor="white", linewidth=1.2)

    plt.title(" Temperature by City", fontsize=14, pad=18)
    plt.ylabel("Temperature (°C)")
    plt.grid(alpha=0.3, linestyle="--")

    plt.tight_layout()
    plt.pause(0.1)

def plot_stock(df):
    if df is None or df.empty:
        print("[Error] No stock data to plot")
        return
    if "Close" not in df.columns:
        print("[Error] Missing 'Close' column in DataFrame")
        print(df)
        return

    plt.clf()

    x = df.index
    y = df["Close"]

    plt.plot(
        x,
        y,
        linewidth=2.5,
        marker="o",
        markersize=6,
        markerfacecolor="white",
        markeredgewidth=1.5
    )

    plt.title("📈 Stock Closing Prices", fontsize=16, pad=20)
    plt.xlabel("DateTime")
    plt.ylabel("Price")
    plt.grid(alpha=0.3, linestyle="--")

    plt.tight_layout()
    plt.pause(0.1)
