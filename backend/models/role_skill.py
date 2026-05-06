from sqlalchemy import Column, Integer, ForeignKey, Numeric
from database import Base

class RoleSkill(Base):
    __tablename__ = "role_skills"

    role_id = Column(Integer, ForeignKey("job_roles.id"), primary_key=True)
    skill_id = Column(Integer, ForeignKey("skills.id"), primary_key=True)
    required_level = Column(Integer)   # ✅ correct
    weight = Column(Numeric(3, 2))

