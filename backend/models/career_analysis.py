from sqlalchemy import Column, Integer, ForeignKey, Float, String, DateTime
from sqlalchemy.sql import func
from database import Base


class CareerAnalysis(Base):
    __tablename__ = "career_analyses"

    id = Column(Integer, primary_key=True, index=True)

    # Student
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Job role analysed
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False)

    # AI evaluation output
    score = Column(Float, nullable=False)                 # 0–100
    readiness_level = Column(String(50), nullable=False)  # Beginner / Intermediate / Advanced

    created_at = Column(DateTime(timezone=True), server_default=func.now())
