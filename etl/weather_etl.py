import pandas as pd

def transform_weather(raw_data):
    """Transform raw weather JSON into pandas DataFrame safely"""
    if not raw_data:
        print("[DEBUG] raw_data is None")
        return None

    df = pd.DataFrame([{
        "City": raw_data.get("name", "Unknown"),
        "Temperature (°C)": raw_data.get("main", {}).get("temp", 0),
        "Humidity (%)": raw_data.get("main", {}).get("humidity", 0),
        "Weather": raw_data.get("weather", [{}])[0].get("description", "Unknown")
    }])

    print("[DEBUG] DataFrame columns:", df.columns)
    print("[DEBUG] DataFrame content:\n", df)
    return df
