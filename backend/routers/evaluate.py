from fastapi import APIRouter


router = APIRouter(prefix="/api/evaluate", tags=["Evaluate"])

@router.post("/start")
def start_test(data: dict):
    return {
        "test_id": 1,
        "status": "started",
        "role_id": data.get("role_id")
    }
