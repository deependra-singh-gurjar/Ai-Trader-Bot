import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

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

# ====================
# Parameters To Test
# ====================

gap_values = [
    0.10,
    0.15,
    0.20,
    0.25,
    0.30,
    0.31,
    0.35,
    0.40,
    0.50
]

tp_values = [
    0.002,
    0.003,
    0.004,
    0.005
]

sl_values = [
    0.001,
    0.0015,
    0.002,
    0.0025
]

results = []

# ====================
# Grid Search
# ====================

total_runs = (
    len(gap_values)
    * len(tp_values)
    * len(sl_values)
)

run_number = 0

for gap_threshold in gap_values:

    for tp_pct in tp_values:

        for sl_pct in sl_values:

            position = None
            entry_price = None

            trades = []

            for i in range(200, len(df)):

                current = df.iloc[:i + 1]

                last = current.iloc[-1]

                current_price = last["close"]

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
                    /
                    last["ema_50"]
                ) * 100

                # ====================
                # Momentum
                # ====================

                last_3 = current.tail(3)

                green = (
                    last_3["close"]
                    >
                    last_3["open"]
                ).sum()

                red = (
                    last_3["close"]
                    <
                    last_3["open"]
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
                    and
                    gap_percent > gap_threshold
                    and
                    momentum == "STRONG_BEARISH"
                    and
                    volume == "HIGH"
                    and
                    current_price < last["ema_200"]
                )

                # ====================
                # Open Short
                # ====================

                if (
                    sell_signal
                    and
                    position is None
                ):

                    position = "SHORT"

                    entry_price = current_price

                    continue

                # ====================
                # Manage Trade
                # ====================

                if position == "SHORT" and entry_price is not None:

                    tp_price = (
                        entry_price
                        * (1 - tp_pct)
                    )

                    sl_price = (
                        entry_price
                        * (1 + sl_pct)
                    )

                    candle_low = last["low"]
                    candle_high = last["high"]

                    if candle_low <= tp_price:

                        profit = (
                            entry_price
                            - tp_price
                        )

                        trades.append(profit)

                        position = None
                        entry_price = None

                    elif candle_high >= sl_price:

                        profit = (
                            entry_price
                            - sl_price
                        )

                        trades.append(profit)

                        position = None
                        entry_price = None

            run_number += 1
            print(
                f"Running "
                f"{run_number}/{total_runs} "
                f"Gap={gap_threshold} "
                f"TP={tp_pct} "
                f"SL={sl_pct}"
            )

            # ====================
            # Metrics
            # ====================

            if len(trades) == 0:
                continue

            wins = [
                t for t in trades
                if t > 0
            ]

            losses = [
                t for t in trades
                if t <= 0
            ]

            total_profit = sum(trades)

            win_rate = (
                len(wins)
                /
                len(trades)
                * 100
            )

            profit_factor = (
                abs(
                    sum(wins)
                    /
                    sum(losses)
                )
                if len(losses) > 0
                else 0
            )

            results.append(
                {
                    "gap": gap_threshold,
                    "tp": tp_pct,
                    "sl": sl_pct,
                    "trades": len(trades),
                    "win_rate": round(
                        win_rate,
                        2
                    ),
                    "profit_factor": round(
                        profit_factor,
                        2
                    ),
                    "total_profit": round(
                        total_profit,
                        2
                    )
                }
            )

# ====================
# Results
# ====================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="profit_factor",
    ascending=False
)

results_df.to_csv(
    "grid_search_results.csv",
    index=False
)

print(
    "\nSaved grid_search_results.csv"
)

for row in results_df.head(20).to_dict("records"):

    print(row)

    