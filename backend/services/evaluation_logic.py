def should_continue(level: str, score: int, max_score: int) -> bool:
    percentage = (score / max_score) * 100

    thresholds = {
        "beginner": 50,
        "intermediate": 60,
        "expert": 70
    }

    return percentage >= thresholds[level]
