from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import jwt_required
from pymongo import DESCENDING

from backend.core.extensions import socketio
from backend.core.validation import require_fields
from backend.services.analytics_service import get_recent_activities, normalize_activity
from backend.services.ml_service import predict


activities_bp = Blueprint("activities", __name__)


@activities_bp.route("/activities", methods=["POST"])
@jwt_required()
def log_activity():
    payload = request.get_json(silent=True) or {}
    err = require_fields(payload, ["user_id"])
    if err:
        return err

    event_type = payload.get("event_type") or payload.get("action") or "page_view"
    pages_visited = payload.get("pages_visited") or [payload.get("page", "home")]
    doc = {
        "user_id": str(payload["user_id"]),
        "event_type": event_type,
        "action": event_type,
        "timestamp": datetime.now(timezone.utc),
        "session_duration": float(payload.get("session_duration", 0)),
        "pages_visited": pages_visited,
        "page": payload.get("page") or pages_visited[0],
        "device": payload.get("device") or payload.get("device_type") or "unknown",
        "browser": payload.get("browser", "unknown"),
        "country": payload.get("country") or payload.get("location") or "unknown",
        "purchase_amount": float(payload.get("purchase_amount", 0)),
        "churned": bool(payload.get("churned", False)),
    }
    try:
        pred = predict(
            {
                "session_duration": doc["session_duration"],
                "purchase_amount": doc["purchase_amount"],
                "is_bounce": int(1 if doc["session_duration"] < 30 else 0),
                "events_count": int(len(pages_visited)),
                "days_since_last_seen": int(payload.get("days_since_last_seen", 10)),
            }
        )
        doc["segment_label"] = pred["segment_label"]
        doc["churn_probability"] = pred["churn_probability"]
        doc["churned"] = bool(pred["predicted_churn"])
    except Exception:
        # Keep ingestion non-blocking even if models are unavailable.
        doc["segment_label"] = "Unassigned"

    collection = current_app.config["COLLECTIONS"]["activities"]
    result = collection.insert_one(doc)
    normalized = normalize_activity({**doc, "_id": result.inserted_id})

    socketio.emit("activity:new", normalized, namespace="/live")
    socketio.emit(
        "dashboard:refresh",
        {"message": "new_event", "user_id": normalized["user_id"]},
        namespace="/live",
    )
    return jsonify({"message": "activity logged", "id": str(result.inserted_id)}), 201


@activities_bp.route("/activities", methods=["GET"])
@jwt_required()
def fetch_activities():
    limit = request.args.get("limit", default=50, type=int)
    collection = current_app.config["COLLECTIONS"]["activities"]
    rows = get_recent_activities(collection, limit=min(max(limit, 1), 500))
    return jsonify({"count": len(rows), "activities": rows}), 200


def ensure_activity_indexes(app):
    collection = app.config["COLLECTIONS"]["activities"]
    collection.create_index([("timestamp", DESCENDING)])
    collection.create_index("user_id")
    collection.create_index("event_type")
    collection.create_index([("user_id", 1), ("timestamp", -1)])
