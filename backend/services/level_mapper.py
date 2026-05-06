LEVEL_MAP = {
    1: "beginner",
    2: "intermediate",
    3: "expert"
}

def map_required_level(level_int: int) -> str:
    return LEVEL_MAP[level_int]
