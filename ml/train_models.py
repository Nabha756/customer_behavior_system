from pathlib import Path

import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "sample_user_activities.csv"
MODEL_DIR = BASE_DIR / "ml" / "models"
SEGMENT_LABELS = [
    "Power Buyers",
    "Loyal Customers",
    "Window Shoppers",
    "High-Risk Users",
    "Impulse Buyers",
]


def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. Generate it using: python data/generate_dummy_data.py"
        )
    return pd.read_csv(DATA_PATH)


def feature_engineering(df: pd.DataFrame):
    df = df.copy()
    if "action" not in df.columns and "event_type" in df.columns:
        df["action"] = df["event_type"]
    if "page" not in df.columns and "pages_visited" in df.columns:
        df["page"] = df["pages_visited"].fillna("home")
    if "device_type" not in df.columns and "device" in df.columns:
        df["device_type"] = df["device"]
    if "churn_label" not in df.columns and "churned" in df.columns:
        df["churn_label"] = df["churned"].astype(int)

    df["session_duration"] = df["session_duration"].astype(float)
    df["purchase_amount"] = df["purchase_amount"].astype(float)
    df["is_bounce"] = df.get("is_bounce", 0).astype(int)
    df["events_count"] = df.get("events_count", 1).astype(int)
    df["days_since_last_seen"] = df.get("days_since_last_seen", 10).astype(int)
    df["engagement_score"] = (df["events_count"] * 4) + (df["session_duration"] / 60) - (df["is_bounce"] * 5)
    df["monetary_intensity"] = df["purchase_amount"] / (df["events_count"] + 1)

    page_dummies = pd.get_dummies(df["page"], prefix="page")
    device_dummies = pd.get_dummies(df["device_type"], prefix="device")
    action_dummies = pd.get_dummies(df["action"], prefix="action")

    features = pd.concat(
        [
            df[
                [
                    "session_duration",
                    "purchase_amount",
                    "is_bounce",
                    "events_count",
                    "days_since_last_seen",
                    "engagement_score",
                    "monetary_intensity",
                ]
            ],
            page_dummies,
            device_dummies,
            action_dummies,
        ],
        axis=1,
    )
    target = df["churn_label"].astype(int)
    return features, target


def train():
    print("Loading dataset...")
    df = load_data()
    X, y = feature_engineering(df)
    feature_columns = X.columns.tolist()

    print("Training KMeans segmentation model...")
    kmeans_pipeline = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("kmeans", KMeans(n_clusters=5, random_state=42, n_init=20)),
        ]
    )
    kmeans_pipeline.fit(X)
    cluster_ids = kmeans_pipeline.predict(X)

    cluster_profile = (
        pd.DataFrame(
            {
                "cluster": cluster_ids,
                "purchase_amount": X["purchase_amount"],
                "session_duration": X["session_duration"],
                "days_since_last_seen": X["days_since_last_seen"],
            }
        )
        .groupby("cluster")
        .mean()
    )
    ordered = cluster_profile.sort_values(
        ["purchase_amount", "session_duration", "days_since_last_seen"],
        ascending=[False, False, True],
    ).index.tolist()
    segment_map = {
        ordered[0]: "Power Buyers",
        ordered[1]: "Loyal Customers",
        ordered[2]: "Impulse Buyers",
        ordered[3]: "Window Shoppers",
        ordered[4]: "High-Risk Users",
    }

    print("Training RandomForest churn prediction model...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    rf_model = RandomForestClassifier(
        n_estimators=250,
        random_state=42,
        class_weight="balanced",
        max_depth=10,
    )
    rf_model.fit(X_train, y_train)
    score = rf_model.score(X_test, y_test)
    print(f"RandomForest accuracy: {score:.4f}")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(rf_model, MODEL_DIR / "random_forest.pkl")
    joblib.dump(kmeans_pipeline, MODEL_DIR / "kmeans.pkl")
    joblib.dump(feature_columns, MODEL_DIR / "feature_columns.pkl")
    joblib.dump(segment_map, MODEL_DIR / "segment_map.pkl")

    print("Models saved in ml/models/")


if __name__ == "__main__":
    train()
