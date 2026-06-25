from xgboost import XGBClassifier

from app.common.config import MODEL_PARAMS


def build_model() -> XGBClassifier:
    return XGBClassifier(**MODEL_PARAMS)
