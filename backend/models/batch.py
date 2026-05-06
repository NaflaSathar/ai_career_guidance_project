from sqlalchemy import Column, Integer
from database import Base

class Batch(Base):
    __tablename__ = "batches"

    id = Column(Integer, primary_key=True)
    year = Column(Integer, nullable=False)
