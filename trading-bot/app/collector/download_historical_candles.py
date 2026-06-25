import argparse
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import ccxt
import pandas as pd


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download historical OHLCV candles from Binance.")
    parser.add_argument("--symbol", default="BTC/USDT")
    parser.add_argument("--timeframe", default="5m")
    parser.add_argument("--target-rows", type=int, default=220000)
    parser.add_argument("--batch-size", type=int, default=1000)
    parser.add_argument("--output", default="data/btcusdt_220000.csv")
    return parser.parse_args()


def timeframe_to_minutes(timeframe: str) -> int:
    unit = timeframe[-1]
    value = int(timeframe[:-1])
    if unit == "m":
        return value
    if unit == "h":
        return value * 60
    if unit == "d":
        return value * 1440
    raise ValueError(f"Unsupported timeframe: {timeframe}")


def main() -> None:
    args = parse_args()

    exchange = ccxt.binance({"enableRateLimit": True})
    minutes = timeframe_to_minutes(args.timeframe)

    lookback_minutes = args.target_rows * minutes
    start_dt = datetime.now(timezone.utc) - timedelta(minutes=lookback_minutes)
    since = exchange.parse8601(start_dt.isoformat().replace("+00:00", "Z"))

    all_candles: list[list[float]] = []

    while len(all_candles) < args.target_rows:
        candles = exchange.fetch_ohlcv(
            args.symbol,
            timeframe=args.timeframe,
            since=since,
            limit=args.batch_size,
        )

        if not candles:
            break

        all_candles.extend(candles)
        since = candles[-1][0] + 1

        print(
            f"Fetched {len(all_candles)} candles "
            f"(last={datetime.fromtimestamp(candles[-1][0] / 1000, tz=timezone.utc)})"
        )
        time.sleep(exchange.rateLimit / 1000)

    if not all_candles:
        raise RuntimeError("No candles fetched from exchange.")

    df = pd.DataFrame(
        all_candles,
        columns=["timestamp", "open", "high", "low", "close", "volume"],
    )
    df = df.drop_duplicates(subset=["timestamp"]).sort_values(by="timestamp")
    if len(df) > args.target_rows:
        df = df.tail(args.target_rows)

    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df["timestamp"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)

    print(f"\nSaved {len(df)} rows to {output}")
    print(f"First candle: {df.iloc[0]['timestamp']}")
    print(f"Last candle : {df.iloc[-1]['timestamp']}")


if __name__ == "__main__":
    main()
