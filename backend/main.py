from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base

# IMPORT MODELS (IMPORTANT for SQLAlchemy)
from models import (
    student_profile,
    job_role,
    interested_role,
    evaluation_session,
    evaluation_result,
    user_skill_proficiency,
)
from routers.admin_profile import router as admin_profile_router
from routers.notification_preferences import router as notification_router
from routers.system_logs import router as system_logs_router
from routers.system_backup import router as system_backup_router
from routers.security import router as security_router
from routers.evaluation import router as evaluation_router
from routers.career_guidance import router
from routers.admin_analytics import router as analytics_router

# IMPORT ROUTERS
from routers import (
    auth, 
    student_profile as student_router,
    evaluate,
    profile,
    department,
    branch, 
    batch,
    job_role_skill, 
    career_analysis, 
    student_dashboard, 
    skill,role_skill,
     career_analysis_history,
     admin_job_role,
     notifications,
     admin_students,
     admin_settings,
     skill_category,
     job_role,
     resources,
     resource_types,
    progress,
    admin_dashboard
)


# CREATE APP (ONLY ONCE)
app = FastAPI(title="AI Career Guidance System")

# @app.on_event("startup")
# def startup_event():
#     validate_mappers()

# CREATE TABLES
Base.metadata.create_all(bind=engine)

# MIDDLEWARE
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "*"  # OK for development
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ROUTERS (NOTE THE NAMES)
app.include_router(auth.router)
app.include_router(student_router.router)
app.include_router(profile.router)
app.include_router(evaluate.router)
app.include_router(admin_students.router)
app.include_router(department.router)
app.include_router(branch.router)
app.include_router(batch.router)
app.include_router(job_role.router)
app.include_router(career_analysis.router)
app.include_router(student_dashboard.router)
app.include_router(skill.router)
app.include_router(role_skill.router)
app.include_router(career_analysis_history.router)
app.include_router(admin_job_role.router)
app.include_router(notifications.router)
app.include_router(admin_settings.router)
app.include_router(admin_profile_router)
app.include_router(notification_router)
app.include_router(system_logs_router)
app.include_router(system_backup_router)
app.include_router(security_router)
app.include_router(skill_category.router)
app.include_router(job_role_skill.router)
app.include_router(resources.router)
app.include_router(resource_types.router)
app.include_router(evaluation_router)
app.include_router(router)
app.include_router(progress.router)
app.include_router(analytics_router)
app.include_router(admin_dashboard.router)

@app.get("/")
def root():
    return {"status": "API running"}


