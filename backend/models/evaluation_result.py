from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, UniqueConstraint
from database import Base

class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True)
    session_id = Column(Integer, ForeignKey("evaluation_sessions.id"), nullable=False)
    skill_id = Column(Integer, nullable=False)

    achieved_level = Column(String)
    score = Column(Float)
    max_score = Column(Float)
    passed = Column(Boolean)

    __table_args__ = (
        UniqueConstraint("session_id", "skill_id", name="uq_session_skill"),
    )
