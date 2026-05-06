from fastapi import APIRouter

router = APIRouter(
    prefix="/api/notification_preferences",
    tags=["Notification Preferences"]
)

@router.get("/")
def get_notification_preferences():
    return {
        "email": True,
        "sms": False,
        "in_app": True,
        "weekly": False,
        "default_messages": {
            "roadmap": "",
            "completion": ""
        }
    }

@router.put("/")
def save_notification_preferences(data: dict):
    return {"success": True}
