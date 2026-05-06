from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.job_role import JobRole

router = APIRouter(prefix="/api/admin/job-roles", tags=["Admin Job Roles"])

@router.post("/")
def create_job_role(data: dict, db: Session = Depends(get_db)):
    role = JobRole(
        title=data["title"],
        level=data["level"],
        description=data.get("description"),
        avg_expected_salary=data["avg_expected_salary"]
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    return {"success": True, "id": role.id}



@router.delete("/{role_id}")
def delete_job_role(role_id: int, db: Session = Depends(get_db)):
    db.query(JobRole).filter(JobRole.id == role_id).delete()
    db.commit()
    return {"success": True}
