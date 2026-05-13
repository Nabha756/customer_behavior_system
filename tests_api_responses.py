import json

import requests


BASE_URL = "http://localhost:5000"


def print_json(label, payload):
    print(f"\n--- {label} ---")
    print(json.dumps(payload, indent=2, default=str)[:3000])


def main():
    register_payload = {"email": "admin@example.com", "password": "Admin@123", "name": "Admin"}
    requests.post(f"{BASE_URL}/api/auth/register", json=register_payload, timeout=8)
    login = requests.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": register_payload["email"], "password": register_payload["password"]},
        timeout=8,
    )
    login.raise_for_status()
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    health = requests.get(f"{BASE_URL}/api/health", timeout=8)
    health.raise_for_status()
    print_json("Health", health.json())

    activities = requests.get(f"{BASE_URL}/api/activities?limit=5", headers=headers, timeout=8)
    activities.raise_for_status()
    act_data = activities.json()
    print_json("Activities", act_data)

    analytics = requests.get(f"{BASE_URL}/api/analytics", headers=headers, timeout=8)
    if analytics.status_code >= 400:
        print("\n--- Analytics Error Body ---")
        print(analytics.text)
    analytics.raise_for_status()
    an_data = analytics.json()
    print_json("Analytics", an_data)

    segments = requests.get(f"{BASE_URL}/api/analytics/segments", headers=headers, timeout=8)
    segments.raise_for_status()
    print_json("Segments", segments.json())

    rec = requests.get(f"{BASE_URL}/api/recommendations/user_0001", headers=headers, timeout=8)
    rec.raise_for_status()
    print_json("Recommendations", rec.json())

    print(
        "\nSmoke test passed. "
        f"Fetched {act_data.get('count', 0)} activities and "
        f"{an_data.get('total_events', 0)} analytics source events."
    )


if __name__ == "__main__":
    main()
