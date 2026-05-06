from sqlalchemy import Column, Integer, ForeignKey
from database import Base

class InterestedRole(Base):
    __tablename__ = "student_interested_roles"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="CASCADE"), primary_key=True)
