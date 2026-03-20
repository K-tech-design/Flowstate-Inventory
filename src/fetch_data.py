import requests
import pandas as pd
import os
import sys
from datetime import datetime

from src.utils.exception import CustomException
from src.utils.logger import logging


def fetch_historical_data(symbol="BTCUSDT", interval="1m", limit=500):
    try:
        logging.info("Fetching data from Binance API")

        url = "https://api.binance.com/api/v3/klines"

        params = {
            "symbol": symbol,
            "interval": interval,
            "limit": limit
        }

        response = requests.get(url, params=params)

        if response.status_code != 200:
            raise Exception(f"API failed: {response.status_code}")

        data = response.json()

        columns = [
            "open_time", "open", "high", "low", "close", "volume",
            "close_time", "qav", "num_trades",
            "taker_base_vol", "taker_quote_vol", "ignore"
        ]

        df = pd.DataFrame(data, columns=columns)

        logging.info("Data fetched successfully")

        # TRANSFORMATIONS

        numeric_cols = ["open", "high", "low", "close", "volume",
                        "qav", "taker_base_vol", "taker_quote_vol"]

        df[numeric_cols] = df[numeric_cols].astype(float)

        df["open_time"] = pd.to_datetime(df["open_time"], unit="ms")
        df["close_time"] = pd.to_datetime(df["close_time"], unit="ms")

        logging.info("Transformation completed")

        return df

    except Exception as e:
        logging.error(" Error in fetching historical data")
        raise CustomException(e, sys)


def save_data(df, path="data/btc_data.csv"):
    try:
        os.makedirs("data", exist_ok=True)

        # IMPORTANT: overwrite, not append
        df.to_csv(path, index=False, encoding="utf-8")

        logging.info(f" Data saved to {path}")

    except Exception as e:
        logging.error("Error saving data")
        raise CustomException(e, sys)


# MAIN

if __name__ == "__main__":
    df = fetch_historical_data()
    save_data(df)

    print(df.head())