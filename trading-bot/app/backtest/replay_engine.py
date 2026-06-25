import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

for i in range(1, 6):

    current_market = df.iloc[:i]

    print("\n" + "=" * 40)

    print(
        f"Replay Step {i}"
    )

    print(
        current_market[
            ["timestamp", "close"]
        ]
    )