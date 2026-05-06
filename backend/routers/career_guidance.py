# routes/career_guidance.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(prefix="/api/career-guidance", tags=["Career Guidance"])

@router.get("/overview")
def career_overview(user_id: int, db: Session = Depends(get_db)):

    roadmaps = db.execute("""
        SELECT COUNT(*) FROM roadmaps WHERE user_id = :uid
    """, {"uid": user_id}).scalar()

    completed_items = db.execute("""
        SELECT COUNT(*)
        FROM course_enrollments
        WHERE user_id = :uid AND status = 'completed'
    """, {"uid": user_id}).scalar()

    ongoing_courses = db.execute("""
        SELECT COUNT(*)
        FROM course_enrollments
        WHERE user_id = :uid AND status = 'in_progress'
    """, {"uid": user_id}).scalar()

    return {
        "active_roadmaps": roadmaps,
        "completed_items": completed_items,
        "ongoing_courses": ongoing_courses
    }

@router.get("/roadmaps")
def list_roadmaps(user_id: int, status: str = "all", db: Session = Depends(get_db)):

    base_query = """
        SELECT roadmap_id, title, status, progress_percent, created_at
        FROM roadmaps
        WHERE user_id = :uid
    """

    if status != "all":
        base_query += " AND status = :status"

    rows = db.execute(base_query, {
        "uid": user_id,
        "status": status
    }).fetchall()

    return [
        {
            "roadmap_id": r.roadmap_id,
            "title": r.title,
            "status": r.status,
            "progress": r.progress_percent,
            "created_at": r.created_at
        } for r in rows
    ]

@router.post("/generate")
def generate_roadmap(
    payload: dict,
    db: Session = Depends(get_db)
):
    # ✅ get user_id from frontend (same as other files)
    user_id = payload.get("user_id")
    job_role_id = payload.get("job_role_id")

    if not user_id or not job_role_id:
        raise HTTPException(status_code=400, detail="Missing user_id or job_role_id")

    roadmap_id = db.execute("""
        INSERT INTO roadmaps (user_id, job_role_id, title, status)
        VALUES (:uid, :jid, 'AI Generated Roadmap', 'active')
        RETURNING roadmap_id
    """, {
        "uid": user_id,
        "jid": job_role_id
    }).scalar()

    db.commit()

    return {
        "roadmap_id": roadmap_id,
        "message": "Roadmap generated successfully"
    }

@router.get("/roadmaps/{roadmap_id}")
def roadmap_details(roadmap_id: int, db: Session = Depends(get_db)):

    rows = db.execute("""
        SELECT
            r.roadmap_id,
            r.title AS roadmap_title,
            r.status AS roadmap_status,
            r.progress_percent,
            rs.roadmap_skill_id,
            rs.skill_name,
            rs.skill_order,
            res.id AS resource_id,
            res.title AS resource_title,
            res.url AS resource_url,
            res.resource_type,
            res.duration
        FROM roadmaps r
        JOIN roadmap_skills rs
          ON rs.roadmap_id = r.roadmap_id
        JOIN roadmap_skill_resources rsr
          ON rsr.roadmap_skill_id = rs.roadmap_skill_id
        JOIN resources res
          ON res.id = rsr.resource_id
        WHERE r.roadmap_id = :rid
        ORDER BY rs.skill_order, res.id
    """, {"rid": roadmap_id}).fetchall()

    if not rows:
        raise HTTPException(status_code=404, detail="Roadmap not found")

    response = {
        "roadmap_id": rows[0].roadmap_id,
        "title": rows[0].roadmap_title,
        "status": rows[0].roadmap_status,
        "skills": []
    }

    skill_map = {}

    for row in rows:
        if row.roadmap_skill_id not in skill_map:
            skill_map[row.roadmap_skill_id] = {
                "skill_id": row.roadmap_skill_id,
                "skill_name": row.skill_name,
                "order": row.skill_order,
                "resources": []
            }
            response["skills"].append(skill_map[row.roadmap_skill_id])

        skill_map[row.roadmap_skill_id]["resources"].append({
            "resource_id": row.resource_id,
            "title": row.resource_title,
            "type": row.resource_type,
            "duration": row.duration,
            "url": row.resource_url
        })

    return response


    skills = db.execute("""
        SELECT
            rs.roadmap_skill_id,
            rs.skill_name
        FROM roadmap_skills rs
        WHERE rs.roadmap_id = :rid
        ORDER BY rs.skill_order
    """, {"rid": roadmap_id}).fetchall()

    result = []

    for skill in skills:
        levels = db.execute("""
            SELECT level_id, level_name, is_locked
            FROM skill_levels
            WHERE roadmap_skill_id = :rsid
            ORDER BY level_number
        """, {"rsid": skill.roadmap_skill_id}).fetchall()

        level_data = []
        for lvl in levels:
            courses = db.execute("""
                SELECT
                    lc.course_id,
                    r.title,
                    r.url,
                    ce.status,
                    ce.progress_percent
                FROM level_courses lc
                JOIN resources r ON r.id = lc.resource_id
                LEFT JOIN course_enrollments ce
                  ON ce.course_id = lc.course_id
                WHERE lc.level_id = :lid
            """, {"lid": lvl.level_id}).fetchall()

            level_data.append({
                "level_name": lvl.level_name,
                "locked": lvl.is_locked,
                "courses": [
                    {
                        "course_id": c.course_id,
                        "title": c.title,
                        "url": c.url,
                        "status": c.status,
                        "progress": c.progress_percent
                    } for c in courses
                ]
            })

        result.append({
            "skill": skill.skill_name,
            "levels": level_data
        })

    return result

@router.post("/course-progress")
def update_course_progress(
    user_id: int,
    course_id: int,
    progress: int,
    db: Session = Depends(get_db)
):
    # Update course progress
    db.execute("""
        UPDATE course_enrollments
        SET progress_percent = :p,
            status = CASE WHEN :p = 100 THEN 'completed' ELSE 'in_progress' END,
            completed_at = CASE WHEN :p = 100 THEN NOW() ELSE NULL END
        WHERE user_id = :uid AND course_id = :cid
    """, {
        "p": progress,
        "uid": user_id,
        "cid": course_id
    })

    # 🔥 AUTO-COMPLETE ROADMAP IF ALL COURSES DONE
    db.execute("""
        UPDATE roadmaps
        SET
            progress_percent = 100,
            status = 'completed',
            updated_at = NOW()
        WHERE roadmap_id IN (
            SELECT r.roadmap_id
            FROM roadmaps r
            JOIN roadmap_skills rs ON rs.roadmap_id = r.roadmap_id
            JOIN skill_levels sl ON sl.roadmap_skill_id = rs.roadmap_skill_id
            JOIN level_courses lc ON lc.level_id = sl.level_id
            LEFT JOIN course_enrollments ce
              ON ce.course_id = lc.course_id
             AND ce.user_id = :uid
            WHERE r.user_id = :uid
            GROUP BY r.roadmap_id
            HAVING COUNT(*) = COUNT(
                CASE WHEN ce.status = 'completed' THEN 1 END
            )
        )
    """, {"uid": user_id})

    db.commit()

    return {"message": "Progress updated"}


@router.get("/summary")
def guidance_summary(user_id: int, db: Session = Depends(get_db)):

    roadmaps = db.execute("""
        SELECT COUNT(*)
        FROM roadmaps
        WHERE user_id = :uid
          AND status = 'ongoing'
    """, {"uid": user_id}).scalar()

    completed_items = db.execute("""
        SELECT COUNT(*)
        FROM roadmaps 
        WHERE user_id = :uid
          AND status = 'completed'
    """, {"uid": user_id}).scalar()

    ongoing_courses = db.execute("""
        SELECT COUNT(*)
        FROM roadmaps
        WHERE user_id = :uid
          AND status = 'in_progress'
    """, {"uid": user_id}).scalar()

    next_action = db.execute("""
        SELECT title
        FROM roadmaps
        WHERE user_id = :uid
          AND status = 'active'
        ORDER BY created_at DESC
        LIMIT 1
    """, {"uid": user_id}).scalar()

    return {
        "roadmaps": roadmaps or 0,
        "completed_items": completed_items or 0,
        "ongoing_courses": ongoing_courses or 0,
        "next_action": next_action or "No active roadmap."
    }

