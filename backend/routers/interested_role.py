from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.interested_role import InterestedRole
from models.job_role import JobRole

router = APIRouter(prefix="/api/student", tags=["Interested Roles"])

@router.get("/{user_id}/interested-roles")
def get_interested_roles(user_id: int, db: Session = Depends(get_db)):
    roles = (
        db.query(JobRole)
        .join(InterestedRole, InterestedRole.job_role_id == JobRole.id)
        .filter(InterestedRole.user_id == user_id)
        .all()
    )
    return roles



@router.post("/{user_id}/interested-roles")
def save_interested_roles(
    user_id: int,
    role_ids: list[int],
    db: Session = Depends(get_db)
):
    # 1️⃣ Remove all existing interested roles for this user
    db.query(InterestedRole).filter(
        InterestedRole.user_id == user_id
    ).delete()

    # 2️⃣ Insert new interested roles
    for role_id in role_ids:
        db.add(
            InterestedRole(
                user_id=user_id,
                job_role_id=role_id
            )
        )

    db.commit()

    return {
        "success": True,
        "message": "Interested roles updated successfully"
    }
