from fastapi import APIRouter
from datetime import datetime

router = APIRouter(
    prefix="/api/system",
    tags=["System Backup"]
)

@router.post("/backup")
def run_backup():
    return {
        "status": "completed",
        "timestamp": datetime.utcnow().isoformat()
    }

@router.put("/backup_settings")
def save_backup_settings(data: dict):
    return {"success": True}
