import pandas as pd

def transform_stock(raw_data, interval="1min"):
    key = f"Time Series ({interval})"
    if key not in raw_data:
        print("Invalid stock data.")
        return None
    df = pd.DataFrame.from_dict(raw_data[key], orient='index')
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()
    df = df.rename(columns={
        "1. open": "Open",
        "2. high": "High",
        "3. low": "Low",
        "4. close": "Close",
        "5. volume": "Volume"
    })
    return df
