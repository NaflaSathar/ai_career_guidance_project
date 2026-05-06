from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(prefix="/api/progress", tags=["Progress"])

@router.get("/summary")
def progress_summary(
    user_id: int,
    db: Session = Depends(get_db)
):
    hours = db.execute("""
        SELECT COALESCE(SUM(r.duration),0)
        FROM resources r
        JOIN roadmap_skill_resources rsr ON rsr.resource_id = r.id
        JOIN roadmap_skills rs ON rs.roadmap_skill_id = rsr.roadmap_skill_id
        JOIN roadmaps rm ON rm.roadmap_id = rs.roadmap_id
        WHERE rm.user_id = :uid
    """, {"uid": user_id}).scalar()

    courses_completed = db.execute("""
        SELECT COUNT(DISTINCT resource_id)
        FROM roadmap_skill_resources rsr
        JOIN roadmaps rm ON rm.roadmap_id = (
            SELECT roadmap_id FROM roadmap_skills
            WHERE roadmap_skill_id = rsr.roadmap_skill_id
        )
        WHERE rm.user_id = :uid
    """, {"uid": user_id}).scalar()

    skills_improved = db.execute("""
        SELECT COUNT(DISTINCT skill_id)
        FROM skill_progress_history
        WHERE user_id = :uid
    """, {"uid": user_id}).scalar()

    readiness = db.execute("""
        SELECT readiness_percent
        FROM job_role_readiness_history
        WHERE user_id = :uid
        ORDER BY recorded_at DESC
        LIMIT 1
    """, {"uid": user_id}).scalar()

    return {
        "total_hours": hours,
        "courses_completed": courses_completed,
        "skills_improved": skills_improved,
        "readiness": readiness or 0
    }


@router.get("/dashboard/{user_id}")
def progress_dashboard(user_id: int, db: Session = Depends(get_db)):

    roadmaps = db.execute("""
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE status = 'completed') AS completed,
            COUNT(*) FILTER (WHERE status IN ('active','ongoing')) AS active,
            ROUND(AVG(progress_percent), 2) AS avg_progress
        FROM roadmaps
        WHERE user_id = :uid
    """, {"uid": user_id}).mappings().first()

    efficiency = db.execute("""
        SELECT final_efficiency
        FROM evaluation_sessions
        WHERE user_id = :uid
          AND status = 'completed'
          AND final_efficiency IS NOT NULL
        ORDER BY created_at DESC
        LIMIT 1
    """, {"uid": user_id}).scalar()

    return {
        "roadmaps_total": roadmaps["total"] or 0,
        "roadmaps_completed": roadmaps["completed"] or 0,
        "roadmaps_active": roadmaps["active"] or 0,
        "average_progress": roadmaps["avg_progress"] or 0,
        "job_role_efficiency": efficiency or 0
    }

@router.get("/roadmaps/{user_id}")
def user_roadmaps(user_id: int, db: Session = Depends(get_db)):
    return db.execute("""
        SELECT
            roadmap_id,
            title,
            job_role_id,
            status,
            progress_percent,
            updated_at
        FROM roadmaps
        WHERE user_id = :uid
        ORDER BY updated_at DESC
    """, {"uid": user_id}).mappings().all()

@router.get("/skills/{user_id}")
def skill_progress(user_id: int, db: Session = Depends(get_db)):
    return db.execute("""
        SELECT
            s.name AS skill,
            h.proficiency_percent,
            h.recorded_at
        FROM skill_progress_history h
        JOIN skills s ON s.id = h.skill_id
        WHERE h.user_id = :uid
        ORDER BY h.recorded_at
    """, {"uid": user_id}).mappings().all()

@router.get("/job-role-readiness/{user_id}/{job_role_id}")
def job_role_readiness(user_id: int, job_role_id: int, db: Session = Depends(get_db)):
    return db.execute("""
        SELECT readiness_percent, recorded_at
        FROM job_role_readiness_history
        WHERE user_id = :uid
          AND job_role_id = :rid
        ORDER BY recorded_at
    """, {
        "uid": user_id,
        "rid": job_role_id
    }).mappings().all()

@router.get("/skill-trends")
def skill_trends(
    user_id: int,
    range: str = "weekly",
    db: Session = Depends(get_db)
):
    rows = db.execute("""
        SELECT
            s.name,
            h.proficiency_percent,
            h.recorded_at
        FROM skill_progress_history h
        JOIN skills s ON s.id = h.skill_id
        WHERE h.user_id = :uid
        ORDER BY h.recorded_at
    """, {"uid": user_id}).mappings().all()

    labels = sorted({str(r["recorded_at"]) for r in rows})
    datasets = {}

    for r in rows:
        datasets.setdefault(r["name"], []).append(r["proficiency_percent"])

    return {
        "labels": labels,
        "datasets": [
            {
                "label": k,
                "data": v,
                "tension": 0.4
            } for k, v in datasets.items()
        ]
    }

@router.get("/readiness-trend")
def readiness_trend(
    user_id: int,
    range: str = "weekly",
    db: Session = Depends(get_db)
):
    rows = db.execute("""
        SELECT readiness_percent, recorded_at
        FROM job_role_readiness_history
        WHERE user_id = :uid
        ORDER BY recorded_at
    """, {"uid": user_id}).mappings().all()

    return {
        "labels": [str(r["recorded_at"]) for r in rows],
        "values": [r["readiness_percent"] for r in rows]
    }
@router.get("/course-status")
def course_status(
    user_id: int,
    db: Session = Depends(get_db)
):
    completed = db.execute("""
        SELECT COUNT(*) FROM roadmaps
        WHERE user_id = :uid AND status = 'completed'
    """, {"uid": user_id}).scalar()

    ongoing = db.execute("""
        SELECT COUNT(*) FROM roadmaps
        WHERE user_id = :uid AND status IN ('active','ongoing')
    """, {"uid": user_id}).scalar()

    return {
        "labels": ["Completed", "Ongoing"],
        "values": [completed, ongoing]
    }

@router.get("/recent-courses")
def recent_courses(
    user_id: int,
    db: Session = Depends(get_db)
):
    rows = db.execute("""
        SELECT
            r.title,
            s.name AS skill,
            rm.status,
            rm.progress_percent,
            r.duration
        FROM resources r
        JOIN roadmap_skill_resources rsr ON rsr.resource_id = r.id
        JOIN roadmap_skills rs ON rs.roadmap_skill_id = rsr.roadmap_skill_id
        JOIN roadmaps rm ON rm.roadmap_id = rs.roadmap_id
        JOIN skills s ON s.id = rs.skill_id
        WHERE rm.user_id = :uid
        ORDER BY rm.updated_at DESC
        LIMIT 5
    """, {"uid": user_id}).mappings().all()

    return [
        {
            "title": r["title"],
            "skill": r["skill"],
            "status": "Completed" if r["status"] == "completed" else "Ongoing",
            "progress": r["progress_percent"],
            "time_spent": r["duration"]
        } for r in rows
    ]
