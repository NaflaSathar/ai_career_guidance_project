# from sqlalchemy import Column, Integer, String, Text, TIMESTAMP
# from sqlalchemy.sql import func
# from database import Base

# class Resource(Base):
#     __tablename__ = "resources"

#     id = Column(Integer, primary_key=True)
#     title = Column(String(255), nullable=False)
#     resource_type = Column(String(50), nullable=False)
#     skill_category = Column(String(100), nullable=False)
#     difficulty = Column(String(20), nullable=False)
#     duration = Column(Integer)
#     provider = Column(String(150))
#     url = Column(Text)
#     description = Column(Text)
#     created_at = Column(TIMESTAMP, server_default=func.now())

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    resource_type = Column(String(50), nullable=False)
    difficulty = Column(String(20), nullable=False)
    duration = Column(Integer)
    provider = Column(String(150))
    url = Column(Text)
    description = Column(Text)
    created_at = Column(DateTime, server_default=func.now())

    skill_id = Column(Integer, ForeignKey("skills.id"), nullable=False)

    # ✅ ONLY this relationship
    skill = relationship("Skill", back_populates="resources")
