from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.resource import Resource

router = APIRouter(prefix="/api/resources", tags=["Resources"])


from sqlalchemy.orm import joinedload
from models.skill import Skill

@router.get("/")
def get_resources(db: Session = Depends(get_db)):
    resources = (
        db.query(Resource)
        .options(
            joinedload(Resource.skill)
            .joinedload(Skill.category)
        )
        .order_by(Resource.created_at.desc())
        .all()
    )

    return [
        {
            "id": r.id,
            "title": r.title,
            "resource_type": r.resource_type,
            "difficulty": r.difficulty,
            "duration": r.duration,
            "provider": r.provider,
            "url": r.url,
            "skill_name": r.skill.name,
            "category_name": r.skill.category.name
        }
        for r in resources
    ]



@router.post("/")
def create_resource(data: dict, db: Session = Depends(get_db)):
    resource = Resource(**data)
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource


@router.put("/{resource_id}")
def update_resource(resource_id: int, data: dict, db: Session = Depends(get_db)):
    resource = db.query(Resource).filter(Resource.id == resource_id).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    for key, value in data.items():
        setattr(resource, key, value)

    db.commit()
    return {"success": True}


@router.delete("/{resource_id}")
def delete_resource(resource_id: int, db: Session = Depends(get_db)):
    resource = db.query(Resource).filter(Resource.id == resource_id).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")

    db.delete(resource)
    db.commit()
    return {"success": True}
