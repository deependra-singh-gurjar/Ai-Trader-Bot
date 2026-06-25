

import pandas as pd
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
)
from xgboost import XGBClassifier

print("SCRIPT STARTED")
# ====================
# Load Dataset
# ====================

df = pd.read_csv("data/rule_dataset.csv")

# Remove non-features

df = df.drop(columns=["timestamp"])

# ====================
# Train/Test Split
# ====================

split_idx = int(len(df) * 0.8)

train_df = df.iloc[:split_idx]

test_df = df.iloc[split_idx:]

X_train = train_df.drop(columns=["target"])

y_train = train_df["target"]

X_test = test_df.drop(columns=["target"])

y_test = test_df["target"]

# ====================
# Train Model
# ====================

model = XGBClassifier(
    n_estimators=300,
    max_depth=4,
    learning_rate=0.03,
    scale_pos_weight=1.7,
    random_state=42,
)

model.fit(X_train, y_train)

# ====================
# Evaluation
# ====================

predictions = model.predict(X_test)

print("\n===== REPORT =====\n")

print(classification_report(y_test, predictions))

print("\n===== CONFUSION MATRIX =====\n")

print(confusion_matrix(y_test, predictions))

# ====================
# Feature Importance
# ====================

importance = pd.DataFrame(
    {"feature": X_train.columns, "importance": model.feature_importances_}
)

importance = importance.sort_values(by="importance", ascending=False)

print("\n===== IMPORTANCE =====\n")

print(importance.head(20))

# ====================
# Threshold Analysis
# ====================

probabilities = model.predict_proba(X_test)[:, 1]

for threshold in [0.6, 0.7, 0.8]:
    mask = probabilities >= threshold

    selected = y_test[mask]

    if len(selected) == 0:
        continue

    accuracy = selected.mean() * 100

    print(f"\nThreshold={threshold}")

    print(f"Signals={len(selected)}")

    print(f"WinRate={accuracy:.2f}%")

# ====================
# Save
# ====================

model.save_model("models/rule_filter.json")

print("\nModel Saved")
