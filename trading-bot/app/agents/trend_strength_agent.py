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

last = df.iloc[-1]

gap = abs(
    last["ema_20"]
    - last["ema_50"]
)

gap_percent = (
    gap
    /
    last["ema_50"]
) * 100

print(
    f"EMA20: {last['ema_20']:.2f}"
)

print(
    f"EMA50: {last['ema_50']:.2f}"
)

print(
    f"Gap %: {gap_percent:.4f}"
)

if gap_percent > 1:

    print(
        "Trend Strength: VERY_STRONG"
    )

elif gap_percent > 0.5:

    print(
        "Trend Strength: STRONG"
    )

elif gap_percent > 0.2:

    print(
        "Trend Strength: MEDIUM"
    )

else:

    print(
        "Trend Strength: WEAK"
    )