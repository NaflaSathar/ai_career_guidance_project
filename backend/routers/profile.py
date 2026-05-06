from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.student_profile import StudentProfile

router = APIRouter(
    prefix="/api/profile",
    tags=["Profile"]
)

# ----------------------------------------
# GET PROFILE
# ----------------------------------------
@router.get("/{user_id}")
def get_student_profile(user_id: int, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == user_id
    ).first()

    if not profile:
        return {"exists": False}

    return {
        "exists": True,
        "full_name": profile.full_name,
        "roll_no": profile.roll_no,
        "department_id": profile.department_id,
        "branch_id": profile.branch_id,
        "batch_year": profile.batch_year,
        "dob": profile.dob,
        "bio": profile.bio
    }


# ----------------------------------------
# CREATE / UPDATE PROFILE
# ----------------------------------------
@router.put("/{user_id}")
def save_student_profile(
    user_id: int,
    data: dict,
    db: Session = Depends(get_db)
):
    if not data.get("roll_no"):
        raise HTTPException(status_code=400, detail="roll_no is required")

    if not data.get("batch_year"):
        raise HTTPException(status_code=400, detail="batch_year is required")

    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == user_id
    ).first()

    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)

    # ✅ STORE ONLY REQUIRED FIELDS
    profile.full_name = data.get("full_name")
    profile.roll_no = data["roll_no"]
    profile.department_id = data.get("department_id")
    profile.branch_id = data.get("branch_id")
    profile.batch_year = data["batch_year"]
    profile.dob = data.get("dob")
    profile.bio = data.get("bio")

    try:
        db.commit()
        db.refresh(profile)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Profile save failed")

    return {"success": True}
