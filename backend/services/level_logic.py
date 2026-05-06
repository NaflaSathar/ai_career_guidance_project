LEVEL_ORDER = ["beginner", "intermediate", "expert"]

def get_levels_to_test(required_level: str):
    # Normalize legacy / invalid levels
    if required_level == "advanced":
        required_level = "expert"

    idx = LEVEL_ORDER.index(required_level)
    return LEVEL_ORDER[: idx + 1]
