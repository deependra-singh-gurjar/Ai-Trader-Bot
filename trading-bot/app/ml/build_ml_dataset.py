import pandas as pd
from pathlib import Path
import sys

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.common.config import (
    ATR_SL_MULTIPLIER,
    ATR_TP_MULTIPLIER,
    BTC_CANDLES_FILE,
    INDICATOR_WARMUP,
    LOOKAHEAD_CANDLES,
    ML_DATASET_FILE,
    MIN_SL_PCT,
    MIN_TP_PCT,
    SL_PCT,
    TP_PCT,
)
from app.common.features import FEATURE_COLUMNS, compute_feature_row, compute_short_trade_target
from app.common.indicators import add_indicators


def main() -> None:
    raw = pd.read_csv(BTC_CANDLES_FILE)
    df = add_indicators(raw)

    rows = []

    for i in range(INDICATOR_WARMUP, len(df) - LOOKAHEAD_CANDLES):
        current = df.iloc[: i + 1]

        target = compute_short_trade_target(
            df=df,
            entry_idx=i,
            lookahead=LOOKAHEAD_CANDLES,
            tp_pct=TP_PCT,
            sl_pct=SL_PCT,
            atr_tp_multiplier=ATR_TP_MULTIPLIER,
            atr_sl_multiplier=ATR_SL_MULTIPLIER,
            min_tp_pct=MIN_TP_PCT,
            min_sl_pct=MIN_SL_PCT,
        )
        if target is None:
            continue

        features = compute_feature_row(current)
        features["source_idx"] = i
        features["target"] = target
        rows.append(features)

    dataset = pd.DataFrame(rows).dropna()
    dataset = dataset[["source_idx"] + FEATURE_COLUMNS + ["target"]]

    ML_DATASET_FILE.parent.mkdir(parents=True, exist_ok=True)
    dataset.to_csv(ML_DATASET_FILE, index=False)

    print("\n===== DATASET =====")
    print(f"Rows: {len(dataset)}")
    print(f"Columns: {len(dataset.columns)}")
    print("\nTarget Distribution:")
    print(dataset["target"].value_counts())
    print(f"\nSaved: {ML_DATASET_FILE}")


if __name__ == "__main__":
    main()
