from sqlalchemy import Column, Integer, String, Text
from database import Base

class JobRole(Base):
    __tablename__ = "job_roles"

    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    level = Column(String(50))
    description = Column(Text, nullable=True)
    avg_expected_salary = Column(Integer)
