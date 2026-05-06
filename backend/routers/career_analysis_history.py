from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.career_analysis import CareerAnalysis

router = APIRouter(prefix="/api/career-analysis", tags=["Career Analysis History"])

@router.get("/user/{user_id}")
def get_user_analysis(user_id: int, db: Session = Depends(get_db)):
    return db.query(CareerAnalysis)\
        .filter(CareerAnalysis.user_id == user_id)\
        .order_by(CareerAnalysis.created_at.desc())\
        .all()
