from datetime import datetime, timezone
import logging

from flask import Blueprint, jsonify, request
from pymongo.errors import PyMongoError

from backend.ml_service import predict_user_behavior
from backend.services import calculate_analytics, get_user_activities


def create_api_blueprint(activity_collection):
    api_bp = Blueprint("api", __name__, url_prefix="/api")
    logger = logging.getLogger("customer_behavior.api")

    @api_bp.route("/activities", methods=["POST"])
    def log_activity():
        payload = request.get_json(silent=True) or {}
        logger.info("POST /api/activities payload_keys=%s", list(payload.keys()))

        required_fields = ["user_id", "action", "session_duration", "page"]
        missing_fields = [field for field in required_fields if field not in payload]
        if missing_fields:
            return jsonify({"error": f"Missing required fields: {', '.join(missing_fields)}"}), 400

        event = {
            "user_id": str(payload["user_id"]),
            "action": str(payload["action"]),
            "session_duration": float(payload["session_duration"]),
            "page": str(payload["page"]),
            "device_type": payload.get("device_type", "unknown"),
            "location": payload.get("location", "unknown"),
            "purchase_amount": float(payload.get("purchase_amount", 0)),
            "is_bounce": int(payload.get("is_bounce", 0)),
            "timestamp": datetime.now(timezone.utc),
        }

        try:
            result = activity_collection.insert_one(event)
            logger.info("Activity inserted id=%s", result.inserted_id)
            return jsonify({"message": "Activity logged", "id": str(result.inserted_id)}), 201
        except PyMongoError as exc:
            logger.exception("Database insert failed")
            return jsonify({"error": f"Database insert failed: {exc}"}), 500

    @api_bp.route("/activities", methods=["GET"])
    def fetch_activities():
        limit = request.args.get("limit", default=200, type=int)
        limit = min(max(limit, 1), 1000)
        try:
            data = get_user_activities(activity_collection, limit=limit)
            logger.info("GET /api/activities limit=%s returned=%s", limit, len(data))
            return jsonify({"count": len(data), "activities": data}), 200
        except PyMongoError as exc:
            logger.exception("Database fetch failed")
            return jsonify({"error": f"Database fetch failed: {exc}"}), 500

    @api_bp.route("/analytics", methods=["GET"])
    def fetch_analytics():
        try:
            all_activities = list(activity_collection.find())
            logger.info("GET /api/analytics source_records=%s", len(all_activities))
            analytics = calculate_analytics(all_activities)
            churn_risk_users = [
                item["user_id"]
                for item in analytics["most_active_users"]
                if item["event_count"] < 3
            ][:10]
            analytics["churn_risk_users"] = churn_risk_users
            analytics["source_collection"] = activity_collection.name
            return jsonify(analytics), 200
        except PyMongoError as exc:
            logger.exception("Analytics fetch failed")
            return jsonify({"error": f"Analytics fetch failed: {exc}"}), 500

    @api_bp.route("/predict", methods=["POST"])
    def predict():
        payload = request.get_json(silent=True) or {}
        try:
            result = predict_user_behavior(payload)
            return jsonify(result), 200
        except FileNotFoundError as exc:
            return jsonify({"error": str(exc)}), 400
        except Exception as exc:
            return jsonify({"error": f"Prediction failed: {exc}"}), 500

    return api_bp
