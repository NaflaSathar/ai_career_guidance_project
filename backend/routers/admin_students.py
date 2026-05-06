from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from passlib.context import CryptContext

from database import get_db
from models.user import User
from models.student_profile import StudentProfile
from models.department import Department
from models.branch import Branch

router = APIRouter(prefix="/api/admin", tags=["Admin"])
pwd = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

# -------------------------------
# GET ALL STUDENTS
# -------------------------------
@router.get("/students")
def get_students(db: Session = Depends(get_db)):
    rows = (
        db.query(
            User.id.label("user_id"),
            User.full_name,
            User.email,
            StudentProfile.roll_no,
            StudentProfile.department_id,
            StudentProfile.branch_id,
            Department.name.label("department"),
            Branch.name.label("branch"),
            StudentProfile.batch_year
        )
        .join(StudentProfile, StudentProfile.user_id == User.id)
        .join(Department, Department.id == StudentProfile.department_id)
        .join(Branch, Branch.id == StudentProfile.branch_id)
        .all()
    )

    return [
        {
            "user_id": r.user_id,
            "roll_no": r.roll_no,
            "full_name": r.full_name,
            "email": r.email,
            "department": r.department,
            "department_id": r.department_id,
            "branch": r.branch,
            "branch_id": r.branch_id,
            "batch_year": r.batch_year
        }
        for r in rows
    ]



# -------------------------------
# CREATE STUDENT
# -------------------------------
@router.post("/students")
def create_student(data: dict, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data["email"]).first():
        raise HTTPException(400, "Email already exists")

    user = User(
        full_name=data["full_name"],
        email=data["email"],
        password_hash=pwd.hash(data["temp_password"]),
        role="student"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    profile = StudentProfile(
        user_id=user.id,
        roll_no=data["roll_no"],
        department_id=data["department_id"],
        branch_id=data["branch_id"],
        batch_year=data["batch_year"]
    )
    db.add(profile)
    db.commit()

    return {"success": True}


# -------------------------------
# DELETE STUDENT
# -------------------------------
@router.delete("/students/{user_id}")
def delete_student(user_id: int, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter_by(user_id=user_id).first()
    if not profile:
        raise HTTPException(404, "Student not found")

    user = db.query(User).filter_by(id=profile.user_id).first()
    db.delete(profile)
    db.delete(user)
    db.commit()

    return {"success": True}


# -------------------------------
# DROPDOWNS
# -------------------------------
@router.get("/departments")
def get_departments(db: Session = Depends(get_db)):
    return db.query(Department).all()


@router.get("/branches")
def get_branches(db: Session = Depends(get_db)):
    return db.query(Branch).all()


@router.get("/batches")
def get_batches():
    year = datetime.now().year
    return [{"id": y, "name": str(y)} for y in range(year - 10, year + 11)]

# -------------------------------
# EDIT STUDENT
# -------------------------------

@router.put("/students/{user_id}")
def update_student(user_id: int, data: dict, db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == user_id
    ).first()

    if not profile:
        raise HTTPException(404, "Student profile not found")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found")

    # USER TABLE (authoritative)
    user.full_name = data.get("full_name", user.full_name)
    user.email = data.get("email", user.email)

    # STUDENT PROFILE
    profile.roll_no = data.get("roll_no", profile.roll_no)
    profile.department_id = data.get("department_id", profile.department_id)
    profile.branch_id = data.get("branch_id", profile.branch_id)
    profile.batch_year = data.get("batch_year", profile.batch_year)

    db.commit()
    return {"success": True}
