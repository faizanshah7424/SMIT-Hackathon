import requests

API_KEY = "d2001d32aff6a1a8366947381cfe475a"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

def fetch_weather(city):
    """Fetch weather data for a city with error handling"""
    try:
        response = requests.get(BASE_URL, params={"q": city, "appid": API_KEY, "units": "metric"})
        print("[DEBUG] API response:", response.text)  
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError:
        print(f"[Error] Invalid city: {city}")
        return None
    except Exception as e:
        print(f"[Error] Weather API failure: {e}")
        return None
