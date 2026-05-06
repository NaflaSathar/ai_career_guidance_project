LEVEL_RANK = {
    "beginner": 1,
    "intermediate": 2,
    "expert": 3
}

def is_higher_level(new_level, old_level):
    return LEVEL_RANK[new_level] > LEVEL_RANK[old_level]
