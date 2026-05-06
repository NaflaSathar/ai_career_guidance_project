from sqlalchemy import Column, Integer, Text, ForeignKey, String
from database import Base

class AdminProfile(Base):
    __tablename__ = "admin_profiles"

    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    name = Column(Text, nullable=False)
    email = Column(String(255), unique=True, nullable=True)
    bio = Column(Text)
    avatar_url = Column(Text)
