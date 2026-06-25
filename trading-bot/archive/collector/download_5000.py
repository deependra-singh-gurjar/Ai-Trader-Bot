import ccxt
from datetime import datetime
import pandas as pd
import time

exchange = ccxt.binance({
    "enableRateLimit": True,
    "timeout": 30000
})

all_candles = []

start_date = exchange.parse8601(
    "2026-01-01T00:00:00Z"
)

current_since = start_date

while len(all_candles) < 50000:

    print(f"Current candles: {len(all_candles)}")

    try:

        batch = exchange.fetch_ohlcv(
            "BTC/USDT",
            timeframe="5m",
            since=current_since,
            limit=100
        )

    except Exception as e:

        print(f"\nERROR: {e}")
        print("Sleeping 5 seconds and retrying...\n")

        time.sleep(5)

        continue

    if not batch:
        print("No more candles available")
        break

    all_candles.extend(batch)

    current_since = batch[-1][0] + 1

    if len(batch) < 100:
        print("Reached end of available data")
        break



df = pd.DataFrame(
    all_candles,
    columns=[
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]
)

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    unit="ms"
)

df.to_csv(
    "data/btcusdt_5000.csv",
    index=False
)

print(f"Saved {len(df)} candles")

print("\nFIRST CANDLE")
print(datetime.fromtimestamp(all_candles[0][0] / 1000))

print("\nLAST CANDLE")
print(datetime.fromtimestamp(all_candles[-1][0] / 1000))

print(f"\nTOTAL CANDLES: {len(all_candles)}")
print(all_candles[0])
print(all_candles[-1])


