import pandas as pd

df = pd.read_csv("data/btcusdt_50000.csv")

avg_volume = (
    df["volume"]
    .tail(20)
    .mean()
)

current_volume = (
    df["volume"]
    .iloc[-1]
)

print("\n===== VOLUME =====")

print(f"Current Volume : {current_volume:.2f}")
print(f"Average Volume : {avg_volume:.2f}")

if current_volume > avg_volume:
    print("Volume: HIGH")

else:
    print("Volume: LOW")