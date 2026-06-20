import ccxt
from datetime import datetime

exchange = ccxt.binance()

start_date = exchange.parse8601(
    '2026-06-01T00:00:00Z'
)

batch1 = exchange.fetch_ohlcv(
    'BTC/USDT',
    timeframe='5m',
    since=start_date,
    limit=5
)

print("BATCH 1")

for candle in batch1:
    print(datetime.fromtimestamp(candle[0] / 1000))

last_timestamp = batch1[-1][0]

batch2 = exchange.fetch_ohlcv(
    'BTC/USDT',
    timeframe='5m',
    since=last_timestamp + 1,
    limit=5
)

print("\nBATCH 2")

for candle in batch2:
    print(datetime.fromtimestamp(candle[0] / 1000))