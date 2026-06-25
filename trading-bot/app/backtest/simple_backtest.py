import pandas as pd

# Load data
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

position = None
entry_price = None
entry_time = None

trades = []

for i in range(1, len(df)):

    prev_ema20 = df["ema_20"].iloc[i - 1]
    prev_ema50 = df["ema_50"].iloc[i - 1]

    curr_ema20 = df["ema_20"].iloc[i]
    curr_ema50 = df["ema_50"].iloc[i]

    current_price = df["close"].iloc[i]
    current_time = df["timestamp"].iloc[i]

    buy_signal = (
        prev_ema20 <= prev_ema50
        and
        curr_ema20 > curr_ema50
    )

    sell_signal = (
        prev_ema20 >= prev_ema50
        and
        curr_ema20 < curr_ema50
    )

    # Open Trade
    if buy_signal and position is None:

        position = "LONG"
        entry_price = current_price
        entry_time = current_time

        print(
            f"BUY  {current_time}  {current_price}"
        )

    # Close Trade
    elif sell_signal and position == "LONG":

        exit_price = current_price
        exit_time = current_time

        profit = (
            exit_price
            - entry_price
        )

        trades.append(
            {
                "entry_time": entry_time,
                "exit_time": exit_time,
                "entry": entry_price,
                "exit": exit_price,
                "profit": profit
            }
        )

        print(
            f"SELL {exit_time} {exit_price} Profit={profit:.2f}"
        )

        position = None
        entry_price = None
        entry_time = None

# ==========================
# TRADE REPORT
# ==========================

print("\n===== TRADE REPORT =====")

for idx, trade in enumerate(trades, start=1):

    print(f"\nTrade #{idx}")

    print(
        f"Entry Time : {trade['entry_time']}"
    )

    print(
        f"Exit Time  : {trade['exit_time']}"
    )

    print(
        f"Entry      : {trade['entry']}"
    )

    print(
        f"Exit       : {trade['exit']}"
    )

    print(
        f"Profit     : {trade['profit']:.2f}"
    )

# ==========================
# METRICS
# ==========================

total_trades = len(trades)

winning_trades = [
    t for t in trades
    if t["profit"] > 0
]

losing_trades = [
    t for t in trades
    if t["profit"] <= 0
]

wins = len(winning_trades)
losses = len(losing_trades)

total_profit = sum(
    t["profit"]
    for t in trades
)

win_rate = (
    wins / total_trades * 100
    if total_trades > 0
    else 0
)

avg_win = (
    sum(
        t["profit"]
        for t in winning_trades
    ) / wins
    if wins > 0
    else 0
)

avg_loss = (
    sum(
        t["profit"]
        for t in losing_trades
    ) / losses
    if losses > 0
    else 0
)

print("\n===== RESULTS =====")

print(f"Total Trades : {total_trades}")
print(f"Wins         : {wins}")
print(f"Losses       : {losses}")
print(f"Win Rate     : {win_rate:.2f}%")
print(f"Average Win  : {avg_win:.2f}")
print(f"Average Loss : {avg_loss:.2f}")
print(f"Total Profit : {total_profit:.2f}")