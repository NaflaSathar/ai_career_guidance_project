from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.system_setting import SystemSetting

router = APIRouter(prefix="/api/admin/settings", tags=["Admin Settings"])

@router.get("/")
def get_all_settings(db: Session = Depends(get_db)):
    settings = db.query(SystemSetting).all()
    return [
        {
            "key": s.key,
            "value": s.value,
            "description": s.description
        }
        for s in settings
    ]

@router.put("/{key}")
def update_setting(
    key: str,
    data: dict,
    db: Session = Depends(get_db)
):
    setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if not setting:
        raise HTTPException(status_code=404, detail="Setting not found")

    setting.value = data["value"]
    db.commit()
    return {"success": True}

@router.post("/")
def create_setting(data: dict, db: Session = Depends(get_db)):
    setting = SystemSetting(
        key=data["key"],
        value=data["value"],
        description=data.get("description")
    )
    db.add(setting)
    db.commit()
    return {"success": True}
