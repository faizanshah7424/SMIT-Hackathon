from api_client.weather_api import fetch_weather
from api_client.finance_api import fetch_stock
from etl.weather_etl import transform_weather
from etl.finance_etl import transform_stock
from dashboard.ploting import plot_weather, plot_stock
from cache.caching_api import load_cache, save_cache

def main():
    while True:
        choice = input("Select dataset: 1. Weather 2. Finance 0. Exit: ")

        if choice == "0":
            print("Exiting...")
            break

        elif choice == "1":
            city = input("Enter city name: ")
            cache_key = f"weather_{city}"
            cached = load_cache(cache_key)

            raw = fetch_weather(city)
            if raw:
                save_cache(cache_key, raw)
                df = transform_weather(raw)
                print("[API] Data fetched successfully.")
            elif cached:
                print("[Cache] Using cached data due to API failure.")
                df = transform_weather(cached)
            else:
                print("[Error] No data available for this city.")
                df = None

            plot_weather(df)

        elif choice == "2": 
            symbol = input("Enter stock symbol: ")
            interval = input("Enter interval (1min, 5min, 15min): ")
            cache_key = f"stock_{symbol}_{interval}"
            cached = load_cache(cache_key)

            raw = fetch_stock(symbol, interval)
            if raw:
                save_cache(cache_key, raw)
                df = transform_stock(raw, interval)
                print("[API] Data fetched successfully.")
            elif cached:
                print("[Cache] Using cached data due to API failure.")
                df = transform_stock(cached, interval)
            else:
                print("[Error] No data available for this stock symbol.")
                df = None

            plot_stock(df)

        else:
            print("[Error] Invalid choice!")

if __name__ == "__main__":
    main()
