from pathlib import Path

import joblib
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODELS_DIR = BASE_DIR / "ml" / "models"
RF_PATH = MODELS_DIR / "random_forest.pkl"
KMEANS_PATH = MODELS_DIR / "kmeans.pkl"
FEATURES_PATH = MODELS_DIR / "feature_columns.pkl"
SEGMENT_MAP_PATH = MODELS_DIR / "segment_map.pkl"


def load_models():
    if not RF_PATH.exists() or not KMEANS_PATH.exists() or not FEATURES_PATH.exists():
        raise FileNotFoundError("ML models not found. Please run: python ml/train_models.py")
    rf = joblib.load(RF_PATH)
    kmeans = joblib.load(KMEANS_PATH)
    features = joblib.load(FEATURES_PATH)
    segment_map = joblib.load(SEGMENT_MAP_PATH) if SEGMENT_MAP_PATH.exists() else {}
    return rf, kmeans, features, segment_map


def to_feature_frame(payload, feature_columns):
    row = {c: 0 for c in feature_columns}
    for key, value in payload.items():
        if key in row:
            row[key] = value
    return pd.DataFrame([row], columns=feature_columns)


def predict(payload):
    rf, kmeans, feature_columns, segment_map = load_models()
    X = to_feature_frame(payload, feature_columns)
    churn_prob = float(rf.predict_proba(X)[0][1])
    churn_pred = int(churn_prob >= 0.5)
    cluster_id = int(kmeans.predict(X)[0])
    label = segment_map.get(cluster_id, f"Segment {cluster_id}")

    if churn_prob >= 0.7:
        risk_tier = "high"
    elif churn_prob >= 0.4:
        risk_tier = "medium"
    else:
        risk_tier = "low"

    return {
        "segment_id": cluster_id,
        "segment_label": label,
        "predicted_churn": churn_pred,
        "churn_probability": round(churn_prob, 4),
        "risk_tier": risk_tier,
    }
