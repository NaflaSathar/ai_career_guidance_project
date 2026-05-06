from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float, JSON
from datetime import datetime
from database import Base

class EvaluationSession(Base):
    __tablename__ = "evaluation_sessions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    job_role_id = Column(Integer, nullable=False)
    current_round = Column(Integer, default=1)
    status = Column(String, nullable=False)
    questions = Column(JSON)  # 🔥 MUST BE JSON, NOT TEXT
    final_efficiency = Column(Integer)
