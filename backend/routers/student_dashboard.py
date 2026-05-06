from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db

from models.interested_role import InterestedRole
from models.career_analysis import CareerAnalysis

router = APIRouter(
    prefix="/api/student",
    tags=["Student Dashboard"]
)


@router.get("/dashboard/{user_id}")
def student_dashboard(user_id: int, db: Session = Depends(get_db)):
    interested_roles_count = (
        db.query(InterestedRole)
        .filter(InterestedRole.user_id == user_id)
        .count()
    )

    completed_tests = (
        db.query(CareerAnalysis)
        .filter(CareerAnalysis.user_id == user_id)
        .count()
    )

    avg_score = (
        db.query(CareerAnalysis.score)
        .filter(CareerAnalysis.user_id == user_id)
        .all()
    )

    avg_score = (
        round(sum(s[0] for s in avg_score) / len(avg_score), 2)
        if avg_score else 0
    )

    return {
        "interested_roles": interested_roles_count,
        "completed_tests": completed_tests,
        "avg_score": avg_score
    }
