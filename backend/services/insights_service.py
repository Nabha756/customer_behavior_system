def generate_insights(overview):
    insights = []
    devices = overview.get("device_distribution", {})
    hourly = overview.get("engagement_hourly", {})
    event_dist = overview.get("event_distribution", {})

    total_events = max(overview.get("total_events", 0), 1)
    mobile_share = round((devices.get("mobile", 0) / total_events) * 100, 1)
    desktop_share = round((devices.get("desktop", 0) / total_events) * 100, 1)
    if mobile_share > desktop_share:
        lift = round(mobile_share - desktop_share, 1)
        insights.append(f"Mobile users contribute {lift}% more activity than desktop users.")

    evening_hours = [str(h) for h in range(18, 24)]
    evening_engagement = sum(hourly.get(h, 0) for h in evening_hours)
    day_engagement = sum(v for k, v in hourly.items() if k not in evening_hours)
    if evening_engagement > day_engagement:
        insights.append("Evening sessions show stronger engagement than daytime sessions.")

    purchase = event_dist.get("purchase", 0)
    add_to_cart = event_dist.get("add_to_cart", 0)
    if add_to_cart > 0:
        conversion = round((purchase / add_to_cart) * 100, 1)
        insights.append(f"Cart-to-purchase conversion is currently {conversion}%.")

    if overview.get("conversion_rate", 0) > 0:
        insights.append(
            f"Overall event-level conversion rate is {overview['conversion_rate']}% with revenue {overview['total_revenue']}."
        )

    return insights[:6]
