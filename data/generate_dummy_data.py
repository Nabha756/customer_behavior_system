import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from pymongo import MongoClient


BASE_DIR = Path(__file__).resolve().parent.parent
CSV_OUTPUT = BASE_DIR / "data" / "sample_user_activities.csv"

PAGES = ["home", "pricing", "product", "checkout", "support", "blog"]
ACTIONS = ["view", "click", "add_to_cart", "purchase", "logout"]
DEVICES = ["mobile", "desktop", "tablet"]
LOCATIONS = ["India", "USA", "UK", "Germany", "Canada", "Australia"]


def simulate_user_row(user_id):
    session_duration = round(random.uniform(15, 1200), 2)
    purchase_amount = round(max(0, random.gauss(80, 55)), 2)
    events_count = random.randint(1, 20)
    days_since_last_seen = random.randint(0, 60)
    is_bounce = 1 if session_duration < 30 and events_count <= 2 else 0
    churn_label = 1 if days_since_last_seen > 20 and purchase_amount < 20 else 0

    return {
        "user_id": user_id,
        "action": random.choice(ACTIONS),
        "page": random.choice(PAGES),
        "device_type": random.choice(DEVICES),
        "location": random.choice(LOCATIONS),
        "session_duration": session_duration,
        "purchase_amount": purchase_amount,
        "events_count": events_count,
        "days_since_last_seen": days_since_last_seen,
        "is_bounce": is_bounce,
        "churn_label": churn_label,
        "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=random.randint(1, 90000))).isoformat(),
    }


def generate_csv(rows=1200):
    data = [simulate_user_row(f"user_{idx:04d}") for idx in range(1, rows + 1)]
    df = pd.DataFrame(data)
    CSV_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CSV_OUTPUT, index=False)
    print(f"CSV dummy dataset generated: {CSV_OUTPUT} ({rows} rows)")
    return df


def seed_mongodb(df, mongo_uri="mongodb://localhost:27017", db_name="customer_behavior"):
    client = MongoClient(mongo_uri)
    db = client[db_name]
    collection = db["activities"]

    records = df.to_dict(orient="records")
    collection.delete_many({})
    collection.insert_many(records)
    collection.create_index("timestamp")
    collection.create_index("user_id")

    client.close()
    print(f"MongoDB seeded with {len(records)} records in '{db_name}.activities'")


if __name__ == "__main__":
    generated_df = generate_csv(rows=1200)
    try:
        seed_mongodb(generated_df)
    except Exception as exc:
        print(f"MongoDB seed skipped/failure: {exc}")
