from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.branch import Branch

router = APIRouter(prefix="/api/branches", tags=["Branches"])

@router.get("/")
def get_all_branches(db: Session = Depends(get_db)):
    return db.query(Branch).all()

@router.get("/department/{department_id}")
def get_branches_by_department(department_id: int, db: Session = Depends(get_db)):
    return db.query(Branch).filter(Branch.department_id == department_id).all()
