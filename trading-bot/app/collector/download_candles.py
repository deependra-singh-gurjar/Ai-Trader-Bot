import ccxt
import pandas as pd
from pathlib import Path

exchange = ccxt.binance()

candles = exchange.fetch_ohlcv(
    'BTC/USDT',
    timeframe='5m',
    limit=100
)

df = pd.DataFrame(
    candles,
    columns=[
        'timestamp',
        'open',
        'high',
        'low',
        'close',
        'volume'
    ]
)

df['timestamp'] = pd.to_datetime(
    df['timestamp'],
    unit='ms'
)

Path("data").mkdir(exist_ok=True)

csv_file = "data/btcusdt_5m.csv"

df.to_csv(csv_file, index=False)

print(f"Saved {len(df)} rows to {csv_file}")