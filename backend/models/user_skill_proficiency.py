from sqlalchemy import Column, Integer, String, Float, ForeignKey, UniqueConstraint, DateTime
from datetime import datetime
from database import Base

class UserSkillProficiency(Base):
    __tablename__ = "user_skill_proficiency"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)

    proficiency_level = Column(String, nullable=False)
    confidence_score = Column(Float)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),
    )
