import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

last_3 = df.tail(3)

green = 0
red = 0

for _, row in last_3.iterrows():

    if row["close"] > row["open"]:
        green += 1

    elif row["close"] < row["open"]:
        red += 1

print("\n===== MOMENTUM =====")

print(f"Green: {green}")
print(f"Red  : {red}")

if green == 3:
    print("Momentum: STRONG_BULLISH")

elif red == 3:
    print("Momentum: STRONG_BEARISH")

else:
    print("Momentum: MIXED")