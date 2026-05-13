import math
from collections import defaultdict


def _vectorize_user(events):
    vector = defaultdict(float)
    for e in events:
        vector[f"event:{e.get('event_type', 'unknown')}"] += 1.0
        vector[f"page:{e.get('page', 'unknown')}"] += 1.0
        vector["revenue"] += float(e.get("purchase_amount", 0) or 0)
        vector["duration"] += float(e.get("session_duration", 0) or 0)
    return dict(vector)


def _cosine_similarity(v1, v2):
    keys = set(v1.keys()) | set(v2.keys())
    dot = sum(v1.get(k, 0.0) * v2.get(k, 0.0) for k in keys)
    n1 = math.sqrt(sum((v1.get(k, 0.0) ** 2) for k in keys))
    n2 = math.sqrt(sum((v2.get(k, 0.0) ** 2) for k in keys))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


def build_recommendations(all_activities, target_user_id):
    by_user = defaultdict(list)
    for a in all_activities:
        uid = a.get("user_id", "unknown")
        by_user[uid].append(a)

    if target_user_id not in by_user:
        return {"user_id": target_user_id, "recommendations": []}

    target_vec = _vectorize_user(by_user[target_user_id])
    similarities = []
    for uid, events in by_user.items():
        if uid == target_user_id:
            continue
        score = _cosine_similarity(target_vec, _vectorize_user(events))
        similarities.append((uid, score))

    top_similar = sorted(similarities, key=lambda x: x[1], reverse=True)[:5]
    rec_pages = defaultdict(int)
    for uid, _ in top_similar:
        for event in by_user[uid]:
            rec_pages[event.get("page", "unknown")] += 1

    top_pages = [page for page, _ in sorted(rec_pages.items(), key=lambda x: x[1], reverse=True)[:5]]
    return {
        "user_id": target_user_id,
        "similar_users": [{"user_id": uid, "similarity": round(score, 4)} for uid, score in top_similar],
        "recommendations": [
            {"type": "page_recommendation", "value": page}
            for page in top_pages
            if page != "unknown"
        ],
    }
