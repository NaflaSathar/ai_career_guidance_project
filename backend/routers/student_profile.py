from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session

from database import get_db
from models.job_role import JobRole
from models.interested_role import InterestedRole
from models.student_profile import StudentProfile
from models.skill import Skill
from models.career_analysis import CareerAnalysis
from models.role_skill import RoleSkill 
from models.user_skill_proficiency import UserSkillProficiency
from models.interested_role import InterestedRole



router = APIRouter(
    prefix="/api/student",
    tags=["Student"]
)

# =====================================================
# GET ALL JOB ROLES
# =====================================================
@router.get("/job-roles")
def get_all_job_roles(db: Session = Depends(get_db)):
    return db.query(JobRole).all()


# =====================================================
# GET USER'S INTERESTED ROLES
# =====================================================
@router.get("/{user_id}/interested-roles")
def get_interested_roles(user_id: int, db: Session = Depends(get_db)):
    roles = (
        db.query(InterestedRole.role_id)
        .filter(InterestedRole.user_id == user_id)
        .all()
    )
    return [r.role_id for r in roles]


# =====================================================
# SAVE USER'S INTERESTED ROLES
# =====================================================
@router.post("/{user_id}/interested-roles")
def save_interested_roles(
    user_id: int,
    role_ids: list[int] = Body(...),
    db: Session = Depends(get_db)
):
    # Remove old roles
    db.query(InterestedRole).filter(
        InterestedRole.user_id == user_id
    ).delete()

    # Add new roles
    for role_id in role_ids:
        db.add(
            InterestedRole(
                user_id=user_id,
                role_id=role_id
            )
        )

    db.commit()
    return {"success": True}


# =====================================================
# CREATE / UPDATE STUDENT PROFILE (MINIMAL + SAFE)
# =====================================================
@router.put("/{user_id}/profile")
def save_student_profile(
    user_id: int,
    data: dict,
    db: Session = Depends(get_db)
):
    # Required fields validation
    if not data.get("full_name"):
        raise HTTPException(status_code=400, detail="full_name is required")

    if not data.get("roll_no"):
        raise HTTPException(status_code=400, detail="roll_no is required")

    if not data.get("batch_year"):
        raise HTTPException(status_code=400, detail="batch_year is required")

    profile = (
        db.query(StudentProfile)
        .filter(StudentProfile.user_id == user_id)
        .first()
    )

    # Auto-create profile if not exists
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)

    # ✅ STORE ONLY REQUIRED FIELDS
    profile.full_name = data.get("full_name")
    profile.roll_no = data.get("roll_no")
    profile.department_id = data.get("department_id")
    profile.branch_id = data.get("branch_id")
    profile.batch_year = data.get("batch_year")
    profile.dob = data.get("dob")
    profile.bio = data.get("bio")

    try:
        db.commit()
        db.refresh(profile)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to save student profile"
        )

    return {"success": True}

@router.get("/{user_id}/skills")
def get_student_skills(user_id: int, db: Session = Depends(get_db)):
    try:
        results = (
            db.query(
                Skill.name.label("skill_name"),
                RoleSkill.required_level.label("level"),
                RoleSkill.weight.label("weight")
            )
            .select_from(CareerAnalysis)  # 🔑 anchor
            .join(RoleSkill, RoleSkill.role_id == CareerAnalysis.job_role_id)
            .join(Skill, Skill.id == RoleSkill.skill_id)
            .filter(CareerAnalysis.user_id == user_id)
            .all()
        )

        return [
            {
                "skill_name": r.skill_name,
                "level": r.level,
                "weight": float(r.weight)
            }
            for r in results
        ]

    except Exception as e:
        print("SKILLS QUERY ERROR >>>", e)  # 🔴 DO NOT REMOVE
        raise HTTPException(status_code=500, detail="Failed to fetch skills")

# =====================================================
# GET STUDENT PROFILE
# ====================================================
@router.get("/{user_id}/skill-summary")
def get_skill_summary(user_id: int, db: Session = Depends(get_db)):

    # --------------------------------------------------
    # 1. USER SKILLS
    # --------------------------------------------------
    user_skills = (
        db.query(
            Skill.id.label("skill_id"),
            Skill.name.label("skill_name"),
            UserSkillProficiency.proficiency_level,
            UserSkillProficiency.confidence_score
        )
        .join(UserSkillProficiency, Skill.id == UserSkillProficiency.skill_id)
        .filter(UserSkillProficiency.user_id == user_id)
        .all()
    )

    skills = [
        {
            "skill_id": s.skill_id,
            "skill_name": s.skill_name,
            "proficiency_level": s.proficiency_level,
            "confidence_score": s.confidence_score
        }
        for s in user_skills
    ]

    # --------------------------------------------------
    # 2. JOB ROLE EFFICIENCY
    # --------------------------------------------------
    roles = (
        db.query(JobRole)
        .join(InterestedRole,
              JobRole.id == InterestedRole.role_id)
        .filter(InterestedRole.user_id == user_id)
        .all()
    )

    role_efficiency = []

    for role in roles:
        role_skills = (
            db.query(RoleSkill)
            .filter(RoleSkill.role_id == role.id)
            .all()
        )

        total_weight = sum(float(rs.weight) for rs in role_skills)
        weighted_score = 0.0

        for rs in role_skills:
            usp = (
                db.query(UserSkillProficiency)
                .filter(
                    UserSkillProficiency.user_id == user_id,
                    UserSkillProficiency.skill_id == rs.skill_id
                )
                .first()
            )
            if usp:
                weighted_score += float(usp.confidence_score) * float(rs.weight)

        efficiency = round(
            (weighted_score / total_weight), 2
        ) if total_weight > 0 else 0

        role_efficiency.append({
            "role_id": role.id,
            "role_title": role.title,
            "efficiency": efficiency
        })

    # --------------------------------------------------
    return {
        "skills": skills,
        "job_roles": role_efficiency
    }
