import random
from datetime import datetime, timedelta, timezone

from faker import Faker
from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "customer_behavior"
COLLECTION_NAME = "activities"
TOTAL_RECORDS = 1000

EVENT_TYPES = [
    "page_view",
    "search",
    "add_to_cart",
    "remove_from_cart",
    "checkout_start",
    "purchase",
    "wishlist_add",
    "logout",
]
DEVICES = ["mobile", "desktop", "tablet"]
BROWSERS = ["Chrome", "Firefox", "Safari", "Edge", "Opera"]
COUNTRIES = ["India", "USA", "UK", "Germany", "Canada", "Australia", "Singapore"]
PAGES = [
    "home",
    "category",
    "product",
    "search_results",
    "cart",
    "checkout",
    "profile",
    "support",
]

fake = Faker()


def weighted_event_type():
    # Most sessions have browsing actions; fewer reach purchase.
    return random.choices(
        EVENT_TYPES,
        weights=[30, 18, 14, 6, 8, 5, 10, 9],
        k=1,
    )[0]


def generate_purchase_amount(event_type: str) -> float:
    if event_type != "purchase":
        return 0.0
    # Realistic e-commerce order amount spread.
    return round(max(10, random.gauss(85, 40)), 2)


def generate_pages_visited(event_type: str):
    count = random.randint(1, 4) if event_type in {"logout", "page_view"} else random.randint(2, 8)
    pages = random.sample(PAGES, k=min(count, len(PAGES)))
    if event_type == "purchase" and "checkout" not in pages:
        pages.append("checkout")
    return pages


def generate_session_duration(event_type: str) -> int:
    if event_type in {"page_view", "logout"}:
        return random.randint(20, 300)
    if event_type == "purchase":
        return random.randint(240, 1800)
    return random.randint(60, 1200)


def generate_churn_flag(event_type: str, session_duration: int, pages_count: int, purchase_amount: float) -> bool:
    # Simple behavior-based churn tendency:
    # short session + low engagement + no purchase => higher churn probability.
    churn_score = 0
    if session_duration < 120:
        churn_score += 2
    if pages_count <= 2:
        churn_score += 2
    if purchase_amount == 0:
        churn_score += 1
    if event_type in {"logout", "page_view"}:
        churn_score += 1
    threshold = 3
    return churn_score >= threshold and random.random() < 0.7


def generate_activity_record(index: int):
    event_type = weighted_event_type()
    session_duration = generate_session_duration(event_type)
    pages_visited = generate_pages_visited(event_type)
    purchase_amount = generate_purchase_amount(event_type)

    # Spread events across recent 60 days.
    timestamp = datetime.now(timezone.utc) - timedelta(
        days=random.randint(0, 60),
        minutes=random.randint(0, 1440),
        seconds=random.randint(0, 59),
    )

    return {
        "user_id": f"user_{random.randint(1, 400):04d}",
        "event_type": event_type,
        "timestamp": timestamp,
        "session_duration": session_duration,
        "pages_visited": pages_visited,
        "device": random.choice(DEVICES),
        "browser": random.choice(BROWSERS),
        "country": random.choice(COUNTRIES) if random.random() < 0.85 else fake.country(),
        "purchase_amount": purchase_amount,
        "churned": generate_churn_flag(
            event_type=event_type,
            session_duration=session_duration,
            pages_count=len(pages_visited),
            purchase_amount=purchase_amount,
        ),
    }


def main():
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    records = [generate_activity_record(i) for i in range(TOTAL_RECORDS)]
    result = collection.insert_many(records)

    print(
        f"Successfully inserted {len(result.inserted_ids)} records into "
        f"'{DB_NAME}.{COLLECTION_NAME}'."
    )

    client.close()


if __name__ == "__main__":
    main()
