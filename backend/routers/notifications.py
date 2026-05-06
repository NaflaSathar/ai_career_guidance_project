from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from database import get_db
from models.notification import Notification
from models.user_notification import UserNotification

router = APIRouter(
    prefix="/api/notifications",
    tags=["Notifications"]
)

# 1️⃣ Get notifications for role (student/admin)
@router.get("/{role}")
def get_notifications(role: str, db: Session = Depends(get_db)):
    return db.query(Notification).filter(
        Notification.is_active == True,
        Notification.target_role.in_([role, "all"])
    ).order_by(Notification.created_at.desc()).all()


# 2️⃣ Mark notification as read (user-specific)
@router.post("/{user_id}/{notification_id}/read")
def mark_as_read(
    user_id: int,
    notification_id: int,
    db: Session = Depends(get_db)
):
    record = db.query(UserNotification).filter(
        UserNotification.user_id == user_id,
        UserNotification.notification_id == notification_id
    ).first()

    if not record:
        record = UserNotification(
            user_id=user_id,
            notification_id=notification_id,
            is_read=True
        )
        db.add(record)
    else:
        record.is_read = True

    db.commit()

    return {"success": True}

# 3️⃣ Create a new notification
@router.post("/")
def create_notification(
    data: dict,
    db: Session = Depends(get_db)
):
    notification = Notification(
        title=data["title"],
        message=data["message"],
        type=data.get("type", "info"),
        target_role=data.get("target_role", "all"),
        is_active=True
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return {
        "success": True,
        "id": notification.id
    }

@router.get("/")
def last_notifications(limit: int = Query(5), db: Session = Depends(get_db)):
    rows = db.execute("""
        SELECT title, message
        FROM notifications
        ORDER BY created_at DESC
        LIMIT :limit
    """, {"limit": limit}).fetchall()

    return [{"title": r[0], "message": r[1]} for r in rows]