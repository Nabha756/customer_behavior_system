from pathlib import Path

import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "ml" / "models"
RF_MODEL_PATH = MODEL_DIR / "random_forest.pkl"
KMEANS_MODEL_PATH = MODEL_DIR / "kmeans.pkl"
FEATURE_COLUMNS_PATH = MODEL_DIR / "feature_columns.pkl"


def load_models():
    if not (RF_MODEL_PATH.exists() and KMEANS_MODEL_PATH.exists() and FEATURE_COLUMNS_PATH.exists()):
        raise FileNotFoundError(
            "ML models not found. Please run: python ml/train_models.py"
        )

    rf_model = joblib.load(RF_MODEL_PATH)
    kmeans_model = joblib.load(KMEANS_MODEL_PATH)
    feature_columns = joblib.load(FEATURE_COLUMNS_PATH)
    return rf_model, kmeans_model, feature_columns


def prepare_feature_vector(payload, feature_columns):
    row = {col: 0 for col in feature_columns}
    for col in feature_columns:
        if col in payload:
            row[col] = payload[col]
    return pd.DataFrame([row], columns=feature_columns)


def predict_user_behavior(payload):
    rf_model, kmeans_model, feature_columns = load_models()
    feature_vector = prepare_feature_vector(payload, feature_columns)

    churn_pred = int(rf_model.predict(feature_vector)[0])
    churn_prob = float(rf_model.predict_proba(feature_vector)[0][1])
    segment = int(kmeans_model.predict(feature_vector)[0])

    return {
        "predicted_churn": churn_pred,
        "churn_probability": round(churn_prob, 4),
        "segment": segment,
    }
