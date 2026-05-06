from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session

from database import get_db
from models.admin_profile import AdminProfile
from models.user import User   # ✅ MISSING IMPORT FIXED

router = APIRouter(
    prefix="/api/admin",
    tags=["Admin Profile"]
)

# ----------------------------------------------------
# GET ADMIN PROFILE
# ----------------------------------------------------
@router.get("/profile/{user_id}")
def get_admin_profile(user_id: int, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.id == user_id,
        User.role == "admin"
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="Admin user not found")

    profile = db.query(AdminProfile).filter(
        AdminProfile.user_id == user_id
    ).first()

    # AUTO-CREATE PROFILE IF MISSING
    if not profile:
        profile = AdminProfile(
            user_id=user_id,
            name=user.full_name or "Admin",
            email=user.email,
            bio="",
            avatar_url="https://placehold.co/160x160?text=Avatar"
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)

    # AUTO-SYNC EMAIL
    if not profile.email and user.email:
        profile.email = user.email
        db.commit()

    return {
        "name": profile.name,
        "email": profile.email,
        "bio": profile.bio,
        "avatar_url": profile.avatar_url
    }


# ----------------------------------------------------
# UPDATE ADMIN PROFILE
# ----------------------------------------------------
@router.put("/profile/{user_id}")
def update_admin_profile(
    user_id: int,
    data: dict = Body(...),
    db: Session = Depends(get_db)
):
    profile = db.query(AdminProfile).filter(
        AdminProfile.user_id == user_id
    ).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Admin profile not found")

    profile.name = data.get("name", profile.name)
    profile.bio = data.get("bio", profile.bio)
    profile.avatar_url = data.get("avatar_url", profile.avatar_url)

    # KEEP EMAIL IN SYNC
    if "email" in data and data["email"]:
        profile.email = data["email"]

        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.email = data["email"]

    db.commit()
    return {"success": True}
