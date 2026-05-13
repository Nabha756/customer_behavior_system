from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import jwt_required

from backend.services.analytics_service import normalize_activity
from backend.services.ml_service import predict
from backend.services.recommendation_service import build_recommendations


recommendations_bp = Blueprint("recommendations", __name__)


@recommendations_bp.route("/predict", methods=["POST"])
@jwt_required()
def predict_route():
    payload = request.get_json(silent=True) or {}
    return jsonify(predict(payload))


@recommendations_bp.route("/recommendations/<user_id>", methods=["GET"])
@jwt_required()
def recommendations(user_id):
    activities_col = current_app.config["COLLECTIONS"]["activities"]
    docs = [normalize_activity(d) for d in activities_col.find()]
    return jsonify(build_recommendations(docs, user_id))


@recommendations_bp.route("/alerts", methods=["GET"])
@jwt_required()
def list_alerts():
    alerts_col = current_app.config["COLLECTIONS"]["alerts"]
    alerts = list(alerts_col.find().sort("timestamp", -1).limit(request.args.get("limit", 30, type=int)))
    for item in alerts:
        item["_id"] = str(item["_id"])
    return jsonify({"alerts": alerts})
