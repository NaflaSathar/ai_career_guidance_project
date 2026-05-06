from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.user_skill_proficiency import UserSkillProficiency
from models.skill import Skill

router = APIRouter(prefix="/api/user/skills", tags=["User Skills"])

@router.get("/{user_id}")
def get_user_skills(user_id: int, db: Session = Depends(get_db)):
    rows = db.query(
        Skill.name,
        UserSkillProficiency.proficiency_level,
        UserSkillProficiency.confidence_score
    ).join(Skill).filter(
        UserSkillProficiency.user_id == user_id
    ).all()

    return [
        {
            "skill": r.name,
            "level": r.proficiency_level,
            "confidence": r.confidence_score
        }
        for r in rows
    ]
