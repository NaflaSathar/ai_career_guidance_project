from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_

from database import get_db
from models.skill import Skill
from models.skill_category import SkillCategory

router = APIRouter(prefix="/api/skills", tags=["Skills"])


# -------------------------------------------------
# LIST SKILLS (pagination + search)
# -------------------------------------------------
@router.get("/")
def list_skills(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1),
    search: str | None = None,
    db: Session = Depends(get_db)
):
    q = db.query(Skill).options(joinedload(Skill.category))

    if search:
        q = q.join(SkillCategory).filter(
            or_(
                Skill.name.ilike(f"%{search}%"),
                SkillCategory.name.ilike(f"%{search}%")
            )
        )

    total = q.count()

    items = (
        q.order_by(Skill.name)
         .offset((page - 1) * limit)
         .limit(limit)
         .all()
    )

    return {
        "items": [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "category": {
                    "id": s.category.id,
                    "name": s.category.name
                }
            }
            for s in items
        ],
        "total": total,
        "page": page,
        "total_pages": (total + limit - 1) // limit
    }


# -------------------------------------------------
# GET SINGLE SKILL
# -------------------------------------------------
@router.get("/{skill_id}")
def get_skill(skill_id: int, db: Session = Depends(get_db)):
    skill = (
        db.query(Skill)
        .options(joinedload(Skill.category))
        .filter(Skill.id == skill_id)
        .first()
    )

    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    return {
        "id": skill.id,
        "name": skill.name,
        "description": skill.description,
        "category": {
            "id": skill.category.id,
            "name": skill.category.name
        }
    }


# -------------------------------------------------
# CREATE SKILL
# -------------------------------------------------
@router.post("/")
def create_skill(data: dict, db: Session = Depends(get_db)):
    category = db.query(SkillCategory).filter(
        SkillCategory.id == data["category_id"]
    ).first()

    if not category:
        raise HTTPException(status_code=400, detail="Invalid category_id")

    skill = Skill(
        name=data["name"],
        description=data.get("description"),
        category_id=data["category_id"]
    )

    db.add(skill)
    db.commit()
    db.refresh(skill)

    return {"success": True, "id": skill.id}


# -------------------------------------------------
# UPDATE SKILL
# -------------------------------------------------
@router.put("/{skill_id}")
def update_skill(skill_id: int, data: dict, db: Session = Depends(get_db)):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    if "category_id" in data:
        category = db.query(SkillCategory).filter(
            SkillCategory.id == data["category_id"]
        ).first()
        if not category:
            raise HTTPException(status_code=400, detail="Invalid category_id")
        skill.category_id = data["category_id"]

    skill.name = data.get("name", skill.name)
    skill.description = data.get("description", skill.description)

    db.commit()
    return {"success": True}


# -------------------------------------------------
# DELETE SKILL
# -------------------------------------------------
@router.delete("/{skill_id}")
def delete_skill(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found")

    db.delete(skill)
    db.commit()
    return {"success": True}
