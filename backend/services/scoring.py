PASS_RULES = {
    "beginner": 3,
    "intermediate": 3,
    "expert": 4
}

def is_level_passed(level: str, correct: int):
    return correct >= PASS_RULES[level]
