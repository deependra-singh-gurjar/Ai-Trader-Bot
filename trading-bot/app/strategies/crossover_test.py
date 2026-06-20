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

for i in range(1, len(df)):

    prev_ema20 = df["ema_20"].iloc[i - 1]
    prev_ema50 = df["ema_50"].iloc[i - 1]

    curr_ema20 = df["ema_20"].iloc[i]
    curr_ema50 = df["ema_50"].iloc[i]

    if (
        prev_ema20 <= prev_ema50
        and
        curr_ema20 > curr_ema50
    ):
        print(
            f"BUY  : {df['timestamp'].iloc[i]}"
        )

    elif (
        prev_ema20 >= prev_ema50
        and
        curr_ema20 < curr_ema50
    ):
        print(
            f"SELL : {df['timestamp'].iloc[i]}"
        )