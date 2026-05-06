from models.skill import Skill
from models.role_skill import RoleSkill

# DB integer → semantic level string
LEVEL_MAP = {
    1: "beginner",
    2: "intermediate",
    3: "advanced",
    4: "expert"
}

def get_role_skills(role_id, db):
    rows = (
        db.query(
            Skill.id,
            Skill.name,
            RoleSkill.required_level,
            RoleSkill.weight
        )
        .join(RoleSkill, Skill.id == RoleSkill.skill_id)
        .filter(RoleSkill.role_id == role_id)
        .all()
    )

    return [
        {
            "skill_id": r.id,
            "skill_name": r.name,
            "required_level": LEVEL_MAP.get(
                r.required_level, "beginner"  # safety fallback
            ),
            "weight": r.weight
        }
        for r in rows
    ]
