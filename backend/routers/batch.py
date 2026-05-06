from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.batch import Batch

router = APIRouter(prefix="/api/batches", tags=["Batches"])

@router.get("/")
def get_batches(db: Session = Depends(get_db)):
    return db.query(Batch).order_by(Batch.year).all()
