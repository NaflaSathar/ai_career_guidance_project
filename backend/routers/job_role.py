from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.job_role import JobRole
from models.role_skill import RoleSkill

router = APIRouter(prefix="/api/job-roles", tags=["Job Roles"])


# ----------------------------------------
# LIST ROLES
# ----------------------------------------
@router.get("/")
def list_job_roles(db: Session = Depends(get_db)):
    return db.query(JobRole).order_by(JobRole.id.desc()).all()


# ----------------------------------------
# GET SINGLE ROLE + SKILLS
# ----------------------------------------
@router.get("/{role_id}")
def get_job_role(role_id: int, db: Session = Depends(get_db)):
    role = db.query(JobRole).filter(JobRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    skills = (
        db.query(RoleSkill)
        .filter(RoleSkill.role_id == role_id)
        .all()
    )

    return {
        "id": role.id,
        "title": role.title,
        "level": role.level,
        "description": role.description,
        "avg_expected_salary": role.avg_expected_salary,
        "skills": [
            {
                "skill_id": s.skill_id,
                "required_level": s.required_level,
                "weight": float(s.weight)
            } for s in skills
        ]
    }


# ----------------------------------------
# CREATE ROLE + SKILLS
# ----------------------------------------
@router.post("/")
def create_job_role(data: dict, db: Session = Depends(get_db)):
    role = JobRole(
        title=data["title"],
        level=data.get("level"),
        description=data.get("description"),
        avg_expected_salary=data.get("avg_expected_salary")
    )
    db.add(role)
    db.commit()
    db.refresh(role)

    for s in data.get("skills", []):
        db.add(RoleSkill(
            role_id=role.id,
            skill_id=s["skill_id"],
            required_level=s["required_level"],
            weight=s["weight"]
        ))

    db.commit()
    return {"id": role.id}


# ----------------------------------------
# UPDATE ROLE + SKILLS
# ----------------------------------------
@router.put("/{role_id}")
def update_job_role(role_id: int, data: dict, db: Session = Depends(get_db)):
    role = db.query(JobRole).filter(JobRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    role.title = data["title"]
    role.level = data.get("level")
    role.description = data.get("description")
    role.avg_expected_salary = data.get("avg_expected_salary")

    # reset skills
    db.query(RoleSkill).filter(RoleSkill.role_id == role_id).delete()

    for s in data.get("skills", []):
        db.add(RoleSkill(
            role_id=role_id,
            skill_id=s["skill_id"],
            required_level=s["required_level"],
            weight=s["weight"]
        ))

    db.commit()
    return {"success": True}


# ----------------------------------------
# DELETE ROLE
# ----------------------------------------
@router.delete("/{role_id}")
def delete_job_role(role_id: int, db: Session = Depends(get_db)):
    role = db.query(JobRole).filter(JobRole.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    db.query(RoleSkill).filter(RoleSkill.role_id == role_id).delete()
    db.delete(role)
    db.commit()
    return {"success": True}
