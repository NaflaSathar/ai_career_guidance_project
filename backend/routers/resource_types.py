from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.resource_type import ResourceType

router = APIRouter(prefix="/api/resource-types", tags=["Resource Types"])


@router.get("")
def get_resource_types(db: Session = Depends(get_db)):
    return db.query(ResourceType).order_by(ResourceType.name).all()
