from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.skill_category import SkillCategory

router = APIRouter(
    prefix="/api/skill-categories",
    tags=["Skill Categories"]
)

@router.get("/")
def list_skill_categories(db: Session = Depends(get_db)):
    return db.query(SkillCategory).order_by(SkillCategory.name).all()
