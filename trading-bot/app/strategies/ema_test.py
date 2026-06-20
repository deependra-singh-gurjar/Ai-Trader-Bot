import pandas as pd

df = pd.read_csv("data/btcusdt_500.csv")

df["ema_20"] = (
    df["close"]
    .ewm(span=20, adjust=False)
    .mean()
)

df["ema_50"] = (
    df["close"]
    .ewm(span=50, adjust=False)
    .mean()
)

print(
    df[
        [
            "close",
            "ema_20",
            "ema_50"
        ]
    ].tail(20)
)