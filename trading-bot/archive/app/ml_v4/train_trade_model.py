import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    confusion_matrix
)

from xgboost import XGBClassifier

# ====================
# Load Dataset
# ====================

df = pd.read_csv(
    "data/trade_dataset.csv"
)

print(df.shape)

# ====================
# Features
# ====================

X = df.drop(
    columns=["target"]
)

y = df["target"]

# ====================
# Train/Test
# ====================

X_train, X_test, y_train, y_test = (
    train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )
)

# ====================
# Model
# ====================

model = XGBClassifier(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.03,
    scale_pos_weight=2,
    random_state=42
)

# ====================
# Train
# ====================

model.fit(
    X_train,
    y_train
)

# ====================
# Predict
# ====================

predictions = model.predict(
    X_test
)

probabilities = (
    model.predict_proba(X_test)
)[:,1]

# ====================
# Metrics
# ====================

print("\n===== REPORT =====\n")

print(
    classification_report(
        y_test,
        predictions
    )
)

print("\n===== CONFUSION MATRIX =====\n")

print(
    confusion_matrix(
        y_test,
        predictions
    )
)

# ====================
# Feature Importance
# ====================

importance = pd.DataFrame(
    {
        "feature": X.columns,
        "importance":
            model.feature_importances_
    }
)

importance = importance.sort_values(
    by="importance",
    ascending=False
)

print("\n===== IMPORTANCE =====\n")

print(importance)

# ====================
# Confidence
# ====================

results = X_test.copy()

results["actual"] = y_test.values

results["probability"] = probabilities

for threshold in [
    0.60,
    0.70,
    0.80,
    0.90
]:

    subset = results[
        results["probability"]
        > threshold
    ]

    if len(subset) == 0:
        continue

    accuracy = (
        subset["actual"]
        .mean()
        * 100
    )

    print(
        f"\nThreshold={threshold}"
    )

    print(
        f"Signals={len(subset)}"
    )

    print(
        f"Accuracy={accuracy:.2f}%"
    )

# ====================
# Save Model
# ====================

model.save_model(
    "models/trade_model.json"
)

print("\nModel Saved")