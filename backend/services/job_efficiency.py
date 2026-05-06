# services/job_efficiency.py

LEVEL_WEIGHT = {
    "beginner": 0.4,
    "intermediate": 0.7,
    "expert": 1.0
}

def calculate_job_efficiency(results):
    total = 0.0
    max_total = 0.0

    for r in results:
        if not r["achieved_level"]:
            continue

        weight = float(r["weight"])

        total += LEVEL_WEIGHT[r["achieved_level"]] * weight
        max_total += 1.0 * weight

    if max_total == 0:
        return 0.0

    return round((total / max_total) * 100, 2)
