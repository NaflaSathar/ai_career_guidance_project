from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    category_id = Column(
        Integer,
        ForeignKey("skill_categories.id", ondelete="RESTRICT"),
        nullable=False
    )

    # ORM relationship
    category = relationship("SkillCategory", back_populates="skills")

    resources = relationship("Resource", back_populates="skill")
