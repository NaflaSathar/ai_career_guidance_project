from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.role_skill import RoleSkill

router = APIRouter(prefix="/api/role-skills", tags=["Role Skills"])

@router.post("/")
def assign_skill_to_role(data: dict, db: Session = Depends(get_db)):
    rs = RoleSkill(
        role_id=data["role_id"],
        skill_id=data["skill_id"],
        required_level=data["required_level"],
        weight=data["weight"]
    )
    db.add(rs)
    db.commit()
    return {"success": True}
