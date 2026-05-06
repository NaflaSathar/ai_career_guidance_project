from sqlalchemy import Column, Integer, String
from database import Base

class ResourceType(Base):
    __tablename__ = "resource_types"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
