from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.job_role import JobRole
from models.evaluation_session import EvaluationSession
from models.evaluation_result import EvaluationResult

from services.role_skill_service import get_role_skills
from services.level_logic import get_levels_to_test
from services.gemini_agent import generate_questions
from services.scoring import is_level_passed
from services.user_skill_updater import update_user_skill_proficiency
from services.job_efficiency import calculate_job_efficiency

router = APIRouter(prefix="/api/evaluation", tags=["Evaluation"])

# =================================
# full evaluation
# =================================
@router.post("/start-full/{job_role_id}")
def start_full_evaluation(
    job_role_id: int,
    user_id: int,
    db: Session = Depends(get_db)
):
    # 1️⃣ Validate job role
    role = db.query(JobRole).filter(JobRole.id == job_role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Invalid job role")

    # 2️⃣ 🔥 CHECK EXISTING SESSION (THIS IS WHERE IT GOES)
    existing_session = (
    db.query(EvaluationSession)
    .filter(
        EvaluationSession.user_id == user_id,
        EvaluationSession.job_role_id == job_role_id,
        EvaluationSession.status.in_(["active", "completed"]),
        EvaluationSession.questions.isnot(None)
    )
    .order_by(EvaluationSession.id.desc())
    .first()
)


    # 3️⃣ 🔥 RETURN DB QUESTIONS IF FOUND (STOP HERE)
    if existing_session:
        return {
            "session_id": existing_session.id,
            "job_role": role.title,
            "question_set": existing_session.questions,
            "source": "db"
        }

    # 4️⃣ ONLY IF NOT FOUND → CREATE NEW SESSION
    session = EvaluationSession(
        user_id=user_id,
        job_role_id=job_role_id,
        status="active"
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # 5️⃣ THEN (AND ONLY THEN) GENERATE QUESTIONS (Gemini)
    role_skills = get_role_skills(job_role_id, db)
    full_question_set = []

    for skill in role_skills:
        allowed_levels = get_levels_to_test(skill["required_level"])

        skill_block = {
            "skill_id": skill["skill_id"],
            "skill_name": skill["skill_name"],
            "required_level": skill["required_level"],
            "levels": []
        }

        for level in allowed_levels:
            generated = generate_questions(
                skill_name=skill["skill_name"],
                level=level,
                job_role=role.title
            )

            skill_block["levels"].append({
                "level": level,
                "questions": generated["questions"]
            })

        full_question_set.append(skill_block)

    session.questions = full_question_set
    db.commit()

    return {
        "session_id": session.id,
        "job_role": role.title,
        "question_set": full_question_set,
        "source": "gemini"
    }


# =================================
# submit answers
# ================================
@router.post("/{session_id}/submit")
def submit_answers(session_id: int, payload: dict, db: Session = Depends(get_db)):

    session = db.query(EvaluationSession).get(session_id)
    if not session:
        raise HTTPException(404, "Invalid session")

    skill_id = payload["skill_id"]
    level = payload["level"]
    answers = payload["answers"]

    correct = 0
    max_score = 0

    for skill in session.questions:
        if skill["skill_id"] == skill_id:
            for lvl in skill["levels"]:
                if lvl["level"] == level:
                    for q in lvl["questions"]:
                        max_score += 1
                        if answers.get(str(q["id"])) == q["correct_answer"]:
                            q["user_answer"] = answers[str(q["id"])]
                            q["is_correct"] = True
                            correct += 1
                        else:
                            q["user_answer"] = answers.get(str(q["id"]))
                            q["is_correct"] = False

    passed = is_level_passed(level, correct)

    result = db.query(EvaluationResult).filter_by(
        session_id=session_id,
        skill_id=skill_id
    ).first() or EvaluationResult(
        session_id=session_id,
        skill_id=skill_id
    )

    if passed:
        result.achieved_level = level

    result.score = correct
    result.max_score = max_score
    result.passed = passed

    db.add(result)
    update_user_skill_proficiency(
        db, session.user_id, skill_id, level, correct, max_score
    )

    db.commit()
    return {"passed": passed, "score": correct}
# =================================
# finalize evaluation   
# =================================
@router.post("/{session_id}/complete")
def complete_evaluation(session_id: int, db: Session = Depends(get_db)):

    results = db.query(EvaluationResult).filter_by(session_id=session_id).all()
    role_skills = get_role_skills(
        db.query(EvaluationSession).get(session_id).job_role_id, db
    )

    skill_map = {s["skill_id"]: s["weight"] for s in role_skills}

    efficiency = calculate_job_efficiency([
        {
            "achieved_level": r.achieved_level,
            "weight": skill_map.get(r.skill_id, 1.0)
        } for r in results
    ])

    session = db.query(EvaluationSession).get(session_id)
    session.final_efficiency = efficiency
    session.status = "completed"

    db.commit()
    return {"job_role_efficiency": efficiency}
# ================================
@router.get("/{session_id}")
def get_evaluation_session(session_id: int, db: Session = Depends(get_db)):
    session = db.query(EvaluationSession).get(session_id)

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "session_id": session.id,
        "job_role_id": session.job_role_id,
        "status": session.status,
        "questions": session.questions
    }
