from fastapi import APIRouter

router = APIRouter(prefix="/api/ai-test", tags=["AI Evaluation"])

@router.post("/start")
def start_test(data: dict):
    return {
        "test_id": 1,
        "job_role_id": data["job_role_id"],
        "questions": [
            {"id": 1, "question": "Explain overfitting"},
            {"id": 2, "question": "What is backpropagation?"}
        ]
    }

@router.post("/submit")
def submit_test(data: dict):
    # AI scoring logic will go here
    return {
        "score": 78,
        "readiness_level": "Intermediate"
    }
