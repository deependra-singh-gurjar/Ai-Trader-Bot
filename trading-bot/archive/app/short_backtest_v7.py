import pandas as pd
import pandas_ta as ta

df = pd.read_csv("data/btcusdt_50000.csv")

# ====================
# Indicators
# ====================

df["ema_20"] = df["close"].ewm(
    span=20,
    adjust=False
).mean()

df["ema_50"] = df["close"].ewm(
    span=50,
    adjust=False
).mean()

df["ema_200"] = df["close"].ewm(
    span=200,
    adjust=False
).mean()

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

last_trade_index = -999
COOLDOWN_CANDLES = 5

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
    # Trend
    # ====================

    trend = (
        "UP"
        if last["ema_20"] > last["ema_50"]
        else "DOWN"
    )

    gap = abs(
        last["ema_20"]
        - last["ema_50"]
    )

    gap_percent = (
        gap
        / last["ema_50"]
    ) * 100

    # ====================
    # Momentum
    # ====================

    last_3 = current.tail(3)

    green = (
        last_3["close"]
        > last_3["open"]
    ).sum()

    red = (
        last_3["close"]
        < last_3["open"]
    ).sum()

    if red == 3:
        momentum = "STRONG_BEARISH"
    elif green == 3:
        momentum = "STRONG_BULLISH"
    else:
        momentum = "MIXED"

    # ====================
    # Volume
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

    volume = (
        "HIGH"
        if current_volume > avg_volume
        else "LOW"
    )

    # ====================
    # Signal
    # ====================

    sell_signal = (
        trend == "DOWN"
        and gap_percent > 0.30
        and momentum == "STRONG_BEARISH"
        and volume == "HIGH"
        and current_price < last["ema_200"]
        and current_rsi < 45
    )

    # ====================
    # Open Trade
    # ====================

    if sell_signal and position is None:

        if (
            i - last_trade_index
            < COOLDOWN_CANDLES
        ):
            continue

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
    # Manage Trade
    # ====================

    if position == "SHORT":

        tp_price = (
            entry_price *  (1 - 0.004)
        )

        sl_price = (
            entry_price *  (1 + 0.001)
        )

        candle_low = last["low"]
        candle_high = last["high"]

        # TP

        if candle_low <= tp_price:

            profit = (
                entry_price
                - tp_price
            )

            trades.append(
                {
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

            last_trade_index = i

        # SL

        elif candle_high >= sl_price:

            profit = (
                entry_price
                - sl_price
            )

            trades.append(
                {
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

            last_trade_index = i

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
    sum(
        t["profit"]
        for t in wins
    ) / len(wins)
    if wins
    else 0
)

avg_loss = (
    sum(
        t["profit"]
        for t in losses
    ) / len(losses)
    if losses
    else 0
)

win_rate = (
    len(wins)
    / len(trades)
    * 100
    if trades
    else 0
)

profit_factor = (
    abs(
        sum(
            t["profit"]
            for t in wins
        )
        /
        sum(
            t["profit"]
            for t in losses
        )
    )
    if losses
    else 0
)

expectancy = (
    total_profit
    / len(trades)
    if trades
    else 0
)

# ====================
# Max Losing Streak
# ====================

max_losing_streak = 0
current_losing_streak = 0

for trade in trades:

    if trade["profit"] <= 0:

        current_losing_streak += 1

        max_losing_streak = max(
            max_losing_streak,
            current_losing_streak
        )

    else:

        current_losing_streak = 0

# ====================
# Results
# ====================

print("\n===== RESULTS =====")

print(f"Total Trades      : {len(trades)}")
print(f"Wins              : {len(wins)}")
print(f"Losses            : {len(losses)}")
print(f"Win Rate          : {win_rate:.2f}%")
print(f"Average Win       : {avg_win:.2f}")
print(f"Average Loss      : {avg_loss:.2f}")
print(f"Profit Factor     : {profit_factor:.2f}")
print(f"Total Profit      : {total_profit:.2f}")
print(f"Expectancy        : {expectancy:.2f}")
print(f"Max Losing Streak : {max_losing_streak}")