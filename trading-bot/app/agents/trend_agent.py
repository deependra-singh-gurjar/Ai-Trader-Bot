import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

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

df["trend"] = "SIDEWAYS"

for i in range(len(df)):

    ema20 = df["ema_20"].iloc[i]
    ema50 = df["ema_50"].iloc[i]

    if ema20 > ema50:
        df.loc[i, "trend"] = "UP"

    elif ema20 < ema50:
        df.loc[i, "trend"] = "DOWN"

print(df["trend"].value_counts())