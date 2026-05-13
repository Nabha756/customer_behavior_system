from collections import Counter
from datetime import datetime
from statistics import mean


def parse_ts(value):
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def normalize_activity(item):
    action = item.get("action") or item.get("event_type") or "unknown"
    page = item.get("page")
    if not page:
        pages = item.get("pages_visited") or []
        page = pages[0] if pages else "unknown"
    return {
        "_id": str(item.get("_id", "")),
        "user_id": item.get("user_id", "unknown"),
        "action": action,
        "event_type": action,
        "page": page,
        "session_duration": float(item.get("session_duration", 0) or 0),
        "purchase_amount": float(item.get("purchase_amount", 0) or 0),
        "device": item.get("device") or item.get("device_type") or "unknown",
        "country": item.get("country") or item.get("location") or "unknown",
        "timestamp": item.get("timestamp"),
        "churned": bool(item.get("churned", False)),
    }


def build_overview(activities):
    if not activities:
        return {
            "total_events": 0,
            "active_users": 0,
            "avg_session_duration": 0.0,
            "total_revenue": 0.0,
            "conversion_rate": 0.0,
            "engagement_hourly": {},
            "device_distribution": {},
            "event_distribution": {},
            "country_distribution": {},
            "most_active_users": [],
        }

    user_counter = Counter(a["user_id"] for a in activities if a["user_id"] != "unknown")
    event_counter = Counter(a["event_type"] for a in activities)
    device_counter = Counter(a["device"] for a in activities)
    country_counter = Counter(a["country"] for a in activities)

    hourly = Counter()
    for a in activities:
        ts = parse_ts(a["timestamp"])
        if ts:
            hourly[ts.hour] += 1

    sessions = [a["session_duration"] for a in activities]
    purchases = [a for a in activities if a["purchase_amount"] > 0 or a["event_type"] == "purchase"]
    total_revenue = round(sum(a["purchase_amount"] for a in activities), 2)
    conversion_rate = round((len(purchases) / len(activities)) * 100, 2)

    return {
        "total_events": len(activities),
        "active_users": len(user_counter),
        "avg_session_duration": round(mean(sessions), 2) if sessions else 0.0,
        "total_revenue": total_revenue,
        "conversion_rate": conversion_rate,
        "engagement_hourly": {str(k): v for k, v in sorted(hourly.items())},
        "device_distribution": dict(device_counter),
        "event_distribution": dict(event_counter),
        "country_distribution": dict(country_counter),
        "most_active_users": [
            {"user_id": user_id, "event_count": count}
            for user_id, count in user_counter.most_common(10)
        ],
    }


def get_recent_activities(collection, limit=50):
    docs = list(collection.find().sort("timestamp", -1).limit(limit))
    return [normalize_activity(d) for d in docs]
