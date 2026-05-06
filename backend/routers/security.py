from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from database import get_db
from models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(
    prefix="/api/security",
    tags=["Security"]
)

# ---------------------------
# Change Password
# ---------------------------
@router.post("/change-password")
def change_password(
    data: dict,
    db: Session = Depends(get_db),
    x_user_id: int = Header(...)
):
    user = db.query(User).filter(User.id == x_user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not pwd_context.verify(
        data["current_password"],
        user.hashed_password     # ✅ CORRECT FIELD
    ):
        raise HTTPException(status_code=400, detail="Current password is incorrect")

    user.hashed_password = pwd_context.hash(data["new_password"])
    db.commit()

    return {"success": True}

# ---------------------------
# 2FA APIs
# ---------------------------
@router.post("/2fa/enable")
def enable_2fa():
    return {
        "qr_image_url": "https://placehold.co/200",
        "temp_token": "temp123"
    }

@router.post("/2fa/confirm")
def confirm_2fa(data: dict):
    return {"success": True}

@router.post("/2fa/disable")
def disable_2fa():
    return {"success": True}
