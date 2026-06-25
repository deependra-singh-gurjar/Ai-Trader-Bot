import pandas as pd
from pathlib import Path
import sys
from sklearn.metrics import classification_report, confusion_matrix

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.common.config import ML_DATASET_FILE, MODEL_FILE, TRAIN_SPLIT
from app.common.features import FEATURE_COLUMNS
from app.common.modeling import build_model


def main() -> None:
    df = pd.read_csv(ML_DATASET_FILE)
    split_idx = int(len(df) * TRAIN_SPLIT)
    if split_idx <= 0 or split_idx >= len(df):
        raise ValueError(f"Invalid TRAIN_SPLIT={TRAIN_SPLIT} for dataset size={len(df)}")

    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]

    X_train = train_df[FEATURE_COLUMNS]
    y_train = train_df["target"]
    X_test = test_df[FEATURE_COLUMNS]
    y_test = test_df["target"]

    model = build_model()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("\n===== REPORT =====\n")
    print(classification_report(y_test, predictions))

    print("\n===== CONFUSION MATRIX =====\n")
    print(confusion_matrix(y_test, predictions))

    importance = pd.DataFrame(
        {"feature": FEATURE_COLUMNS, "importance": model.feature_importances_}
    ).sort_values(by="importance", ascending=False)

    print("\n===== IMPORTANCE =====\n")
    print(importance)

    MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    model.save_model(str(MODEL_FILE))
    print(f"\nModel Saved: {MODEL_FILE}")


if __name__ == "__main__":
    main()
