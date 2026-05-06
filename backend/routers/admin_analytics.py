from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db

router = APIRouter(
    prefix="/api/analytics",
    tags=["Admin Analytics"]
)

# =================================================
# KPI OVERVIEW
# =================================================
@router.get("/overview")
def analytics_overview(
    from_: str = Query("", alias="from"),
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    total_students = db.execute(text("""
        SELECT COUNT(*)
        FROM users
        WHERE role = 'student'
    """)).scalar() or 0

    avg_readiness = db.execute(text("""
        SELECT AVG(score)
        FROM career_analyses
    """)).scalar() or 0

    top_role = db.execute(text("""
        SELECT jr.title
        FROM student_interested_roles sir
        JOIN job_roles jr ON jr.id = sir.role_id
        GROUP BY jr.title
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """)).scalar()

    # Lowest score = highest gap
    most_gap_role = db.execute(text("""
        SELECT jr.title
        FROM career_analyses ca
        JOIN job_roles jr ON jr.id = ca.job_role_id
        ORDER BY ca.score ASC
        LIMIT 1
    """)).scalar()

    return {
        "total_students": total_students,
        "avg_readiness": round(float(avg_readiness), 1),
        "top_role": top_role,
        "most_gap_role": most_gap_role
    }


# =================================================
# ENROLLMENTS (BATCH + BRANCH)
# =================================================
@router.get("/enrollments")
def enrollments(
    from_: str = "",
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    # ===============================
    # TOTAL ENROLLMENTS
    # ===============================

    weekly_rows = db.execute(text("""
WITH week_bounds AS (
  SELECT
    (date_trunc('week', CURRENT_DATE + INTERVAL '1 day') - INTERVAL '1 day')::date AS week_start
),
days AS (
  SELECT generate_series(
    (SELECT week_start FROM week_bounds),
    (SELECT week_start FROM week_bounds) + INTERVAL '6 days',
    INTERVAL '1 day'
  )::date AS day
),
counts AS (
  SELECT
    DATE(u.created_at) AS day,
    COUNT(*) AS cnt
  FROM users u
  WHERE u.role = 'student'
    AND DATE(u.created_at) >= (SELECT week_start FROM week_bounds)
  GROUP BY DATE(u.created_at)
)
SELECT
  TO_CHAR(d.day, 'Dy') AS period,
  COALESCE(c.cnt, 0) AS count
FROM days d
LEFT JOIN counts c ON c.day = d.day
ORDER BY d.day;
""")).fetchall()



    monthly_rows = db.execute(text("""
WITH months AS (
  SELECT generate_series(
    date_trunc('month', CURRENT_DATE) - INTERVAL '5 months',
    date_trunc('month', CURRENT_DATE),
    INTERVAL '1 month'
  )::date AS month
),
counts AS (
  SELECT
    date_trunc('month', u.created_at)::date AS month,
    COUNT(*) AS cnt
  FROM users u
  WHERE u.role = 'student'
    AND u.created_at >= date_trunc('month', CURRENT_DATE) - INTERVAL '5 months'
  GROUP BY month
)
SELECT
  TO_CHAR(m.month, 'Mon') AS period,
  COALESCE(c.cnt, 0) AS count
FROM months m
LEFT JOIN counts c ON c.month = m.month
ORDER BY m.month;
""")).fetchall()

    # ===============================
    # BATCH-WISE (MONTHLY)
    # ===============================
    batch_rows = db.execute(text("""
        SELECT
            sp.batch_year::text AS batch,
            TO_CHAR(u.created_at, 'Mon') AS month,
            COUNT(*) AS cnt
        FROM users u
        JOIN student_profiles sp ON sp.user_id = u.id
        WHERE u.role = 'student'
        GROUP BY sp.batch_year, month
        ORDER BY sp.batch_year
    """)).fetchall()

    # ===============================
    # BRANCH-WISE (MONTHLY)
    # ===============================
    branch_rows = db.execute(text("""
        SELECT
            sp.branch AS branch,
            TO_CHAR(u.created_at, 'Mon') AS month,
            COUNT(*) AS cnt
        FROM users u
        JOIN student_profiles sp ON sp.user_id = u.id
        WHERE u.role = 'student'
        GROUP BY sp.branch, month
    """)).fetchall()

    # ===============================
    # PIVOT HELPER
    # ===============================
    def pivot(rows, key):
        labels = sorted({r.month for r in rows})
        series = {}

        for r in rows:
            series.setdefault(getattr(r, key), {m: 0 for m in labels})
            series[getattr(r, key)][r.month] = r.cnt

        return {
            "labels": labels,
            "datasets": [
                {"name": k, "data": [v[m] for m in labels]}
                for k, v in series.items()
            ]
        }

    return {
        "total": {
            "weekly": [{"period": r.period, "count": r.count} for r in weekly_rows],
            "monthly": [{"period": r.period, "count": r.count} for r in monthly_rows],
        },
        "by_batch": pivot(batch_rows, "batch"),
        "by_branch": pivot(branch_rows, "branch"),
    }
# =================================================
# READINESS IMPROVEMENT (LINE CHART)
# =================================================
@router.get("/readiness_improvement")
def readiness_improvement(
    from_: str = "",
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT
            TO_CHAR(created_at, 'Mon') AS month,
            AVG(score) AS avg_score
        FROM career_analyses
        GROUP BY month
        ORDER BY MIN(created_at)
    """)).fetchall()

    return {
        "labels": [r.month for r in rows],
        "values": [round(float(r.avg_score), 1) for r in rows]
    }


# =================================================
# ROLE POPULARITY
# =================================================
@router.get("/role_popularity")
def role_popularity(
    limit: int = 10,
    from_: str = "",
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT
            jr.title,
            COUNT(*) AS cnt
        FROM student_interested_roles sir
        JOIN job_roles jr ON jr.id = sir.role_id
        GROUP BY jr.title
        ORDER BY cnt DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()

    return [
        {"role": r.title, "count": r.cnt}
        for r in rows
    ]


# =================================================
# INSIGHTS
# =================================================
@router.get("/insights")
def insights(
    from_: str = "",
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    insights = []

    top_role = db.execute(text("""
        SELECT jr.title
        FROM student_interested_roles sir
        JOIN job_roles jr ON jr.id = sir.role_id
        GROUP BY jr.title
        ORDER BY COUNT(*) DESC
        LIMIT 1
    """)).scalar()

    if top_role:
        insights.append(f"Most preferred job role is {top_role}")

    weakest_role = db.execute(text("""
        SELECT jr.title
        FROM career_analyses ca
        JOIN job_roles jr ON jr.id = ca.job_role_id
        ORDER BY ca.score ASC
        LIMIT 1
    """)).scalar()

    if weakest_role:
        insights.append(f"Lowest average readiness observed for {weakest_role}")

    return {"insights": insights}


@router.get("/skill_gap_distribution")
def skill_gap_distribution(
    from_: str = "",
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT
            jr.title AS role,
            AVG(100 - jrrh.readiness_percent) AS gap
        FROM job_role_readiness_history jrrh
        JOIN job_roles jr ON jr.id = jrrh.job_role_id
        GROUP BY jr.title
        ORDER BY jr.title
    """)).fetchall()

    return {
        "labels": [r.role for r in rows],
        "values": [round(float(r.gap), 1) for r in rows]
    }

@router.get("/top_skill_gaps")
def top_skill_gaps(
    limit: int = 10,
    from_: str = "",
    to: str = "",
    batch: str = "",
    branch: str = "",
    db: Session = Depends(get_db)
):
    rows = db.execute(text("""
        SELECT
            jr.title AS role,
            AVG(100 - jrrh.readiness_percent) AS gap
        FROM job_role_readiness_history jrrh
        JOIN job_roles jr ON jr.id = jrrh.job_role_id
        GROUP BY jr.title
        ORDER BY gap DESC
        LIMIT :limit
    """), {"limit": limit}).fetchall()

    return [
        {"skill": r.role, "gap_percent": round(float(r.gap), 1)}
        for r in rows
    ]
