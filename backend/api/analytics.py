from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify
from flask_jwt_extended import jwt_required

from backend.services.alerts_service import build_alerts
from backend.services.analytics_service import build_overview, normalize_activity
from backend.services.funnel_service import build_funnel_metrics
from backend.services.insights_service import generate_insights


analytics_bp = Blueprint("analytics", __name__)


def _serialize_alerts(alerts):
    serialized = []
    for alert in alerts:
        row = dict(alert)
        if "_id" in row:
            row["_id"] = str(row["_id"])
        ts = row.get("timestamp")
        if hasattr(ts, "isoformat"):
            row["timestamp"] = ts.isoformat()
        serialized.append(row)
    return serialized


@analytics_bp.route("/analytics", methods=["GET"])
@jwt_required()
def analytics():
    try:
        activities_col = current_app.config["COLLECTIONS"]["activities"]
        docs = [normalize_activity(d) for d in activities_col.find()]
        overview = build_overview(docs)
        funnel = build_funnel_metrics(docs)
        insights = generate_insights(overview)
        alerts = build_alerts(overview)

        # Non-critical writes should not break analytics API responses.
        try:
            if alerts:
                current_app.config["COLLECTIONS"]["alerts"].insert_many([dict(a) for a in alerts])
        except Exception as exc:
            current_app.logger.exception("Failed to persist alerts: %s", exc)

        try:
            snapshot = {
                "created_at": datetime.now(timezone.utc),
                "overview": overview,
                "funnel": funnel,
                "insights": insights,
            }
            current_app.config["COLLECTIONS"]["analytics_snapshots"].insert_one(snapshot)
        except Exception as exc:
            current_app.logger.exception("Failed to persist analytics snapshot: %s", exc)

        alerts_payload = _serialize_alerts(alerts)
        return jsonify(
            {
                **overview,
                "funnel": funnel,
                "insights": insights,
                "alerts": alerts_payload,
                "source_collection": activities_col.name,
            }
        )
    except Exception as exc:
        current_app.logger.exception("Analytics endpoint failed: %s", exc)
        return jsonify({"error": f"Analytics processing failed: {exc}"}), 500


@analytics_bp.route("/analytics/segments", methods=["GET"])
@jwt_required()
def segment_distribution():
    try:
        activities_col = current_app.config["COLLECTIONS"]["activities"]
        docs = [normalize_activity(d) for d in activities_col.find()]
        counter = {}
        for d in docs:
            label = d.get("segment_label") or "Unassigned"
            counter[label] = counter.get(label, 0) + 1
        rows = sorted(
            [{"segment": label, "count": count} for label, count in counter.items()],
            key=lambda x: x["count"],
            reverse=True,
        )
        return jsonify({"segments": rows})
    except Exception as exc:
        current_app.logger.exception("Segments endpoint failed: %s", exc)
        return jsonify({"error": f"Segments processing failed: {exc}"}), 500


@analytics_bp.route("/analytics/funnel", methods=["GET"])
@jwt_required()
def funnel():
    try:
        activities_col = current_app.config["COLLECTIONS"]["activities"]
        docs = [normalize_activity(d) for d in activities_col.find()]
        return jsonify(build_funnel_metrics(docs))
    except Exception as exc:
        current_app.logger.exception("Funnel endpoint failed: %s", exc)
        return jsonify({"error": f"Funnel processing failed: {exc}"}), 500


@analytics_bp.route("/analytics/revenue", methods=["GET"])
@jwt_required()
def revenue():
    try:
        activities_col = current_app.config["COLLECTIONS"]["activities"]
        docs = [normalize_activity(d) for d in activities_col.find()]
        daily = {}
        for d in docs:
            amount = float(d.get("purchase_amount", 0) or 0)
            if amount <= 0:
                continue
            ts = d.get("timestamp")
            if hasattr(ts, "date"):
                day = ts.date().isoformat()
            else:
                # Handle string timestamps from mixed seed data.
                day = str(ts)[:10] if ts else "unknown"
            if day not in daily:
                daily[day] = {"_id": day, "revenue": 0.0, "orders": 0}
            daily[day]["revenue"] += amount
            daily[day]["orders"] += 1
        rows = [daily[k] for k in sorted(daily.keys()) if k != "unknown"]
        for r in rows:
            r["revenue"] = round(r["revenue"], 2)
        return jsonify({"revenue_timeline": rows})
    except Exception as exc:
        current_app.logger.exception("Revenue endpoint failed: %s", exc)
        return jsonify({"error": f"Revenue processing failed: {exc}"}), 500


@analytics_bp.route("/analytics/devices", methods=["GET"])
@jwt_required()
def devices():
    try:
        activities_col = current_app.config["COLLECTIONS"]["activities"]
        docs = [normalize_activity(d) for d in activities_col.find()]
        by_device = {}
        for d in docs:
            device = d.get("device") or "unknown"
            by_device.setdefault(device, {"device": device, "count": 0, "revenue": 0.0})
            by_device[device]["count"] += 1
            by_device[device]["revenue"] += float(d.get("purchase_amount", 0) or 0)
        rows = sorted(by_device.values(), key=lambda x: x["count"], reverse=True)
        for r in rows:
            r["revenue"] = round(r["revenue"], 2)
        return jsonify({"devices": rows})
    except Exception as exc:
        current_app.logger.exception("Devices endpoint failed: %s", exc)
        return jsonify({"error": f"Device analytics failed: {exc}"}), 500
