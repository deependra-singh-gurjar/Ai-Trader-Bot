import pandas as pd

df = pd.read_csv("data/btcusdt_500.csv")

# --------------------
# Indicators
# --------------------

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

# --------------------
# Trading State
# --------------------

position = None

entry_price = None
entry_time = None

trades = []

# --------------------
# Replay Engine
# --------------------

for i in range(50, len(df)):

    current = df.iloc[:i + 1]

    last = current.iloc[-1]

    current_price = last["close"]
    current_time = last["timestamp"]

    # --------------------
    # Trend Agent
    # --------------------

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

    if red == 3:
        momentum = "STRONG_BEARISH"

    elif green == 3:
        momentum = "STRONG_BULLISH"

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
    # SELL Signal
    # --------------------

    sell_signal = (
        trend == "DOWN"
        and
        momentum == "STRONG_BEARISH"
        and
        volume == "HIGH"
    )

    # --------------------
    # Open Short
    # --------------------

    if sell_signal and position is None:

        position = "SHORT"

        entry_price = current_price
        entry_time = current_time

        print(
            f"OPEN SHORT | "
            f"{entry_time} | "
            f"{entry_price}"
        )

        continue

    # --------------------
    # Manage Position
    # --------------------

    if position == "SHORT":

        tp_price = (
            entry_price * (1 - 0.003)
        )

        sl_price = (
            entry_price * (1 + 0.0015)
        )

        # Take Profit

        if current_price <= tp_price:

            profit = (
                entry_price
                - current_price
            )

            trades.append(profit)

            print(
                f"TP HIT | "
                f"{current_time} | "
                f"Profit={profit:.2f}"
            )

            position = None
            entry_price = None
            entry_time = None

        # Stop Loss

        elif current_price >= sl_price:

            profit = (
                entry_price
                - current_price
            )

            trades.append(profit)

            print(
                f"SL HIT | "
                f"{current_time} | "
                f"Profit={profit:.2f}"
            )

            position = None
            entry_price = None
            entry_time = None

# --------------------
# Results
# --------------------

print("\n===== RESULTS =====")

print(f"Trades       : {len(trades)}")
print(f"Total Profit : {sum(trades):.2f}")