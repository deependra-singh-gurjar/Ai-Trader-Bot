import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

# Indicators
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

buy_count = 0
sell_count = 0
wait_count = 0

for i in range(50, len(df)):

    current = df.iloc[:i + 1]

    # --------------------
    # Trend Agent
    # --------------------

    last = current.iloc[-1]

    if last["ema_20"] > last["ema_50"]:
        trend = "UP"
    else:
        trend = "DOWN"

    # --------------------
    # Momentum Agent
    # --------------------

    last_3 = current.tail(3)

    green = 0
    red = 0

    for _, row in last_3.iterrows():

        if row["close"] > row["open"]:
            green += 1

        elif row["close"] < row["open"]:
            red += 1

    if green == 3:
        momentum = "STRONG_BULLISH"

    elif red == 3:
        momentum = "STRONG_BEARISH"

    else:
        momentum = "MIXED"

    # --------------------
    # Volume Agent
    # --------------------

    avg_volume = (
        current["volume"]
        .tail(20)
        .mean()
    )

    current_volume = (
        current["volume"]
        .iloc[-1]
    )

    if current_volume > avg_volume:
        volume = "HIGH"
    else:
        volume = "LOW"

    # --------------------
    # Consensus
    # --------------------

    if (
        trend == "UP"
        and
        momentum == "STRONG_BULLISH"
        and
        volume == "HIGH"
    ):
        signal = "BUY"
        buy_count += 1

    elif (
        trend == "DOWN"
        and
        momentum == "STRONG_BEARISH"
        and
        volume == "HIGH"
    ):
        signal = "SELL"
        sell_count += 1

        print(
            f"SELL | "
            f"{last['timestamp']} | "
            f"Close={last['close']}"
        )

    else:
        signal = "WAIT"
        wait_count += 1

print("\n===== SIGNAL COUNTS =====")

print(f"BUY  : {buy_count}")
print(f"SELL : {sell_count}")
print(f"WAIT : {wait_count}")