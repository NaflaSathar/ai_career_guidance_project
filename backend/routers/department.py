from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.department import Department

router = APIRouter(prefix="/api/departments", tags=["Departments"])

@router.get("/")
# def get_departments(db: Session = Depends(get_db)):
#     return db.query(Department).order_by(Department.name).all()

def list_departments(db: Session = Depends(get_db)):
    rows = db.execute("SELECT id, name FROM departments ORDER BY name").fetchall()
    return [{"id": r[0], "name": r[1]} for r in rows]