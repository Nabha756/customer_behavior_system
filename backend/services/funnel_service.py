FUNNEL_STAGES = ["home", "product", "cart", "checkout", "purchase"]


def build_funnel_metrics(activities):
    stage_counts = {stage: 0 for stage in FUNNEL_STAGES}
    user_paths = {}

    for a in activities:
        uid = a["user_id"]
        page = (a.get("page") or "").lower()
        event_type = (a.get("event_type") or "").lower()
        if uid not in user_paths:
            user_paths[uid] = []

        if page in stage_counts:
            stage_counts[page] += 1
            user_paths[uid].append(page)
        if event_type == "purchase":
            stage_counts["purchase"] += 1
            user_paths[uid].append("purchase")

    common_paths = {}
    for _, path in user_paths.items():
        if not path:
            continue
        compact = " -> ".join(path[:5])
        common_paths[compact] = common_paths.get(compact, 0) + 1

    drops = {}
    for idx in range(len(FUNNEL_STAGES) - 1):
        current_stage = FUNNEL_STAGES[idx]
        next_stage = FUNNEL_STAGES[idx + 1]
        current_count = stage_counts[current_stage]
        next_count = stage_counts[next_stage]
        drops[f"{current_stage}_to_{next_stage}"] = max(current_count - next_count, 0)

    return {
        "stages": stage_counts,
        "drop_offs": drops,
        "common_paths": sorted(
            [{"path": k, "count": v} for k, v in common_paths.items()],
            key=lambda x: x["count"],
            reverse=True,
        )[:10],
    }
