from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.career_analysis import CareerAnalysis

router = APIRouter(prefix="/api/career-analysis", tags=["Career Analysis"])

@router.post("/")
def save_analysis(data: dict, db: Session = Depends(get_db)):
    analysis = CareerAnalysis(
        user_id=data["user_id"],
        job_role_id=data["job_role_id"],
        score=data["score"],
        readiness_level=data["readiness_level"]
    )
    db.add(analysis)
    db.commit()
    return {"success": True}
