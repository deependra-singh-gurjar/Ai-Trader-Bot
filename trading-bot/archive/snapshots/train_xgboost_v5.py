import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier

# ====================
# Load Dataset
# ====================

df = pd.read_csv("data/trade_dataset_v5.csv")

# ====================
# Features
# ====================

X = df.drop(columns=["target"])

y = df["target"]

# ====================
# Split
# ====================

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# ====================
# Train
# ====================

model = XGBClassifier(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.03,
    scale_pos_weight=2,
    random_state=42,
)

model.fit(X_train, y_train)

# ====================
# Predict
# ====================

predictions = model.predict(X_test)

probabilities = (model.predict_proba(X_test))[:, 1]

# ====================
# Report
# ====================

print("\n===== REPORT =====\n")

print(classification_report(y_test, predictions))

print("\n===== CONFUSION MATRIX =====\n")

print(confusion_matrix(y_test, predictions))

# ====================
# Importance
# ====================

importance = pd.DataFrame(
    {"feature": X.columns, "importance": model.feature_importances_}
)

importance = importance.sort_values(by="importance", ascending=False)

print("\n===== IMPORTANCE =====\n")

print(importance)

# ====================
# Save
# ====================

model.save_model("models/trade_model_v5.json")

print("\nModel Saved")
