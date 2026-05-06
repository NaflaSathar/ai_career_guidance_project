from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.role_skill import RoleSkill
from models.skill import Skill

router = APIRouter(prefix="/api/job-roles", tags=["Job Role Skills"])

@router.get("/{role_id}/skills")
def get_role_skills(role_id: int, db: Session = Depends(get_db)):
    data = (
        db.query(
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
            "skill": name,
            "level": level,
            "weightage": float(weight)
        }
        for name, level, weight in data
    ]
