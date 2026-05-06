from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Numeric,
    Date,
    Text,
    DateTime
)
from database import Base
from sqlalchemy.sql import func

class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True)

    # ✅ NEW FIELD
    full_name = Column(String(150), nullable=True)

    roll_no = Column(String(50), unique=True, nullable=True)

    department_id = Column(Integer, ForeignKey("departments.id"))
    branch_id = Column(Integer, ForeignKey("branches.id"))

    # legacy / optional
    branch = Column(String(100), nullable=True)

    batch_year = Column(Integer, nullable=False)
    semester = Column(Integer, nullable=True)

    cgpa = Column(Numeric(3, 2), nullable=True)
    dob = Column(Date, nullable=True)
    bio = Column(Text, nullable=True)
    resume_path = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
