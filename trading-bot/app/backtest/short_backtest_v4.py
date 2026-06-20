import pandas as pd
import pandas_ta as ta
df = pd.read_csv("data/btcusdt_5000.csv")

# ====================
# Indicators
# ====================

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

df["ema_200"] = (
    df["close"]
    .ewm(span=200, adjust=False)
    .mean()
)

df["rsi"] = ta.rsi(
    df["close"],
    length=14
)

# ====================
# Trading State
# ====================

position = None
entry_price = None
entry_time = None

trades = []

# ====================
# Replay Engine
# ====================

for i in range(200, len(df)):

    current = df.iloc[: i + 1]
    last = current.iloc[-1]

    current_price = last["close"]
    current_time = last["timestamp"]
    current_rsi = last["rsi"]

    # ====================
    # Trend Agent
    # ====================

    if last["ema_20"] > last["ema_50"]:
        trend = "UP"
    else:
        trend = "DOWN"

    gap = abs(
        last["ema_20"]
        - last["ema_50"]
    )

    gap_percent = (
        gap
        /
        last["ema_50"]
    ) * 100

    # ====================
    # Momentum Agent
    # ====================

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

    # ====================
    # Volume Agent
    # ====================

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

    # ====================
    # Consensus Signal
    # ====================

    sell_signal = (
        trend == "DOWN"
        and
        gap_percent > 0.31
        and
        momentum == "STRONG_BEARISH"
        and
        volume == "HIGH"
        and
        current_price < last["ema_200"]
        and
        last["rsi"] < 45
    )

    # ====================
    # Open Position
    # ====================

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

    # ====================
    # Manage Position
    # ====================

    if position == "SHORT":

        tp_price = (
            entry_price * (1 - 0.003)
        )

        sl_price = (
            entry_price * (1 + 0.0015)
        )

        candle_low = last["low"]
        candle_high = last["high"]

        # ====================
        # Take Profit
        # ====================

        if candle_low <= tp_price:

            profit = (
                entry_price
                - tp_price
            )

            trades.append(
                {
                    "entry_time": entry_time,
                    "exit_time": current_time,
                    "entry": entry_price,
                    "exit": tp_price,
                    "profit": profit,
                    "result": "WIN"
                }
            )

            print(
                f"TP HIT | "
                f"{current_time} | "
                f"Profit={profit:.2f}"
            )

            position = None
            entry_price = None
            entry_time = None

        # ====================
        # Stop Loss
        # ====================

        elif candle_high >= sl_price:

            profit = (
                entry_price
                - sl_price
            )

            trades.append(
                {
                    "entry_time": entry_time,
                    "exit_time": current_time,
                    "entry": entry_price,
                    "exit": sl_price,
                    "profit": profit,
                    "result": "LOSS"
                }
            )

            print(
                f"SL HIT | "
                f"{current_time} | "
                f"Profit={profit:.2f}"
            )

            position = None
            entry_price = None
            entry_time = None

# ====================
# Metrics
# ====================

wins = [
    t for t in trades
    if t["profit"] > 0
]

losses = [
    t for t in trades
    if t["profit"] <= 0
]

total_profit = sum(
    t["profit"]
    for t in trades
)

avg_win = (
    sum(t["profit"] for t in wins)
    / len(wins)
    if wins else 0
)

avg_loss = (
    sum(t["profit"] for t in losses)
    / len(losses)
    if losses else 0
)

win_rate = (
    len(wins)
    / len(trades)
    * 100
    if trades else 0
)

profit_factor = (
    abs(
        sum(t["profit"] for t in wins)
        /
        sum(t["profit"] for t in losses)
    )
    if losses else 0
)

# ====================
# Results
# ====================

print("\n===== RESULTS =====")

print(f"Total Trades : {len(trades)}")
print(f"Wins         : {len(wins)}")
print(f"Losses       : {len(losses)}")
print(f"Win Rate     : {win_rate:.2f}%")
print(f"Average Win  : {avg_win:.2f}")
print(f"Average Loss : {avg_loss:.2f}")
print(f"Profit Factor: {profit_factor:.2f}")
print(f"Total Profit : {total_profit:.2f}")