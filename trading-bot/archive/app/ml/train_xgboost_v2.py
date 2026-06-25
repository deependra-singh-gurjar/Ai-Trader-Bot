import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix

from xgboost import XGBClassifier

# ====================
# Load Dataset
# ====================

df = pd.read_csv(
    "data/ml_dataset_v2.csv"
)

X = df.drop(
    columns=["target"]
)

y = df["target"]

# ====================
# Train/Test Split
# ====================

X_train, X_test, y_train, y_test = (
    train_test_split(
        X,
        y,
        test_size=0.2,
        shuffle=False
    )
)

# ====================
# Train Model
# ====================

model = XGBClassifier(
    n_estimators=500,
    max_depth=8,
    learning_rate=0.03,
    scale_pos_weight=5,
    random_state=42
)

model.fit(
    X_train,
    y_train
)

# ====================
# Predictions
# ====================

predictions = model.predict(
    X_test
)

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
        "importance": model.feature_importances_
    }
)

importance = (
    importance
    .sort_values(
        by="importance",
        ascending=False
    )
)

print("\n===== IMPORTANCE =====\n")

print(importance)

# ====================
# Save Model
# ====================

model.save_model(
    "xgboost_short_model.json"
)

print(
    "\nModel Saved"
)