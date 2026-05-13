from datetime import datetime, timezone


def build_alerts(overview):
    alerts = []
    now = datetime.now(timezone.utc)

    if overview.get("conversion_rate", 0) < 2:
        alerts.append(
            {
                "type": "engagement_drop",
                "severity": "medium",
                "message": "Conversion rate is below 2%. Review funnel drop-offs.",
                "timestamp": now,
            }
        )
    if overview.get("avg_session_duration", 0) < 60:
        alerts.append(
            {
                "type": "abnormal_activity",
                "severity": "high",
                "message": "Average session duration dropped below 60 seconds.",
                "timestamp": now,
            }
        )
    if overview.get("total_revenue", 0) > 50000:
        alerts.append(
            {
                "type": "high_value_customers",
                "severity": "info",
                "message": "High revenue period detected. Trigger premium retention campaigns.",
                "timestamp": now,
            }
        )
    return alerts
