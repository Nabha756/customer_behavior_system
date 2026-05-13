from collections import Counter
from datetime import datetime
from statistics import mean
from typing import Dict, List

from bson import ObjectId
from pymongo.collection import Collection


def normalize_activity(activity: Dict) -> Dict:
    """Normalize legacy/new schemas into a single response shape."""
    activity["action"] = activity.get("action") or activity.get("event_type") or "unknown"
    activity["page"] = activity.get("page")
    if not activity["page"]:
        pages_visited = activity.get("pages_visited") or []
        activity["page"] = pages_visited[0] if pages_visited else "unknown"
    activity["device_type"] = activity.get("device_type") or activity.get("device") or "unknown"
    activity["location"] = activity.get("location") or activity.get("country") or "unknown"
    activity["purchase_amount"] = float(activity.get("purchase_amount", 0) or 0)
    activity["session_duration"] = float(activity.get("session_duration", 0) or 0)
    return activity


def serialize_activity(activity: Dict) -> Dict:
    activity = normalize_activity(activity)
    activity["_id"] = str(activity["_id"])
    return activity


def parse_timestamp(ts_value):
    if isinstance(ts_value, datetime):
        return ts_value
    if isinstance(ts_value, str):
        try:
            return datetime.fromisoformat(ts_value.replace("Z", "+00:00"))
        except ValueError:
            return None
    return None


def calculate_analytics(activities: List[Dict]) -> Dict:
    if not activities:
        return {
            "total_events": 0,
            "most_active_users": [],
            "average_session_duration_seconds": 0.0,
            "engagement_patterns": {},
            "action_distribution": {},
        }

    normalized = [normalize_activity(dict(item)) for item in activities]

    user_counter = Counter(item.get("user_id") for item in normalized if item.get("user_id"))
    sessions = [item.get("session_duration", 0) for item in normalized if item.get("session_duration") is not None]
    avg_session_duration = round(mean(sessions), 2) if sessions else 0.0

    hourly_engagement = Counter()
    action_distribution = Counter()
    for item in normalized:
        action = item.get("action", "unknown")
        action_distribution[action] += 1
        ts = parse_timestamp(item.get("timestamp"))
        if ts:
            hourly_engagement[ts.hour] += 1

    most_active_users = [
        {"user_id": user_id, "event_count": count}
        for user_id, count in user_counter.most_common(10)
    ]

    engagement_patterns = {str(hour): count for hour, count in sorted(hourly_engagement.items())}

    return {
        "total_events": len(normalized),
        "most_active_users": most_active_users,
        "average_session_duration_seconds": avg_session_duration,
        "engagement_patterns": engagement_patterns,
        "action_distribution": dict(action_distribution),
    }


def get_user_activities(collection: Collection, limit: int = 200):
    cursor = collection.find().sort("timestamp", -1).limit(limit)
    return [serialize_activity(item) for item in cursor]


def get_activity_by_id(collection: Collection, activity_id: str):
    try:
        item = collection.find_one({"_id": ObjectId(activity_id)})
    except Exception:
        return None
    if not item:
        return None
    return serialize_activity(item)
