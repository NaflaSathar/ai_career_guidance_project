from sqlalchemy import Column, Integer, Boolean, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from database import Base

class UserNotification(Base):
    __tablename__ = "user_notifications"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"))
    notification_id = Column(Integer, ForeignKey("notifications.id", ondelete="CASCADE"))
    is_read = Column(Boolean, default=False)
    read_at = Column(TIMESTAMP)
