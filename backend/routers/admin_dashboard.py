from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(prefix="/api/admin", tags=["Admin Dashboard"])

@router.options("/{path:path}")
async def admin_options_handler(path: str):
    return {}
    
@router.get("/summary")
def admin_summary(db: Session = Depends(get_db)):

    total_students = db.execute("""
        SELECT COUNT(*) FROM users WHERE role = 'student'
    """).scalar()

    total_roles = db.execute("""
        SELECT COUNT(*) FROM job_roles
    """).scalar()

    avg_readiness = db.execute("""
        SELECT AVG(score)
        FROM career_analyses
    """).scalar()

    top_role = db.execute("""
        SELECT jr.title
        FROM student_interested_roles sir
        JOIN job_roles jr ON jr.id = sir.role_id
        GROUP BY jr.title
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """).scalar()

    skill_gap_role = db.execute("""
        SELECT jr.title
        FROM career_analyses ca
        JOIN job_roles jr ON jr.id = ca.job_role_id
        ORDER BY ca.score ASC
        LIMIT 1
    """).scalar()

    weekly_enroll = db.execute("""
        SELECT COUNT(*) 
        FROM users
        WHERE role = 'student'
          AND created_at >= NOW() - INTERVAL '7 days'
    """).scalar()

    monthly_enroll = db.execute("""
        SELECT COUNT(*) 
        FROM users
        WHERE role = 'student'
          AND created_at >= NOW() - INTERVAL '30 days'
    """).scalar()

    highest_readiness_role = db.execute("""
        SELECT jr.title
        FROM career_analyses ca
        JOIN job_roles jr ON jr.id = ca.job_role_id
        ORDER BY ca.score DESC
        LIMIT 1
    """).scalar()

    return {
        "total_students": total_students,
        "total_roles": total_roles,
        "avg_readiness": avg_readiness,
        "top_role": top_role,
        "skill_gap_role": skill_gap_role,
        "weekly_enroll": weekly_enroll,
        "monthly_enroll": monthly_enroll,
        "highest_readiness_role": highest_readiness_role
    }
