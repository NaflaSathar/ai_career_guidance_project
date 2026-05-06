from models.user_skill_proficiency import UserSkillProficiency
from services.level_rank import is_higher_level

def update_user_skill_proficiency(db, user_id, skill_id, level, score, max_score):
    confidence = round((score / max_score) * 100, 2)

    record = db.query(UserSkillProficiency).filter_by(
        user_id=user_id,
        skill_id=skill_id
    ).first()

    if not record:
        db.add(UserSkillProficiency(
            user_id=user_id,
            skill_id=skill_id,
            proficiency_level=level,
            confidence_score=confidence
        ))
        return

    if is_higher_level(level, record.proficiency_level):
        record.proficiency_level = level
        record.confidence_score = confidence
