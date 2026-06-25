import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

# Indicators

df["ema20"] = df["close"].ewm(
    span=20,
    adjust=False
).mean()

df["ema50"] = df["close"].ewm(
    span=50,
    adjust=False
).mean()

df["ema200"] = df["close"].ewm(
    span=200,
    adjust=False
).mean()

rows = []

for i in range(200, len(df) - 5):

    current = df.iloc[: i + 1]
    last = current.iloc[-1]

    ema_gap = (
        abs(
            last["ema20"]
            - last["ema50"]
        )
        /
        last["ema50"]
    ) * 100

    avg_volume = (
        current["volume"]
        .tail(20)
        .mean()
    )

    volume_ratio = (
        last["volume"]
        /
        avg_volume
    )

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

    future = df.iloc[
        i + 1 : i + 6
    ]

    target = 0

    if (
        future["low"].min()
        <=
        last["close"] * 0.996
    ):
        target = 1

    rows.append(
        {
            "ema_gap": ema_gap,
            "volume_ratio": volume_ratio,
            "green": green,
            "red": red,
            "price_below_ema200":
                int(
                    last["close"]
                    <
                    last["ema200"]
                ),
            "target": target
        }
    )

dataset = pd.DataFrame(rows)

dataset.to_csv(
    "data/ml_dataset.csv",
    index=False
)

print(dataset.head())
print()
print(dataset["target"].value_counts())