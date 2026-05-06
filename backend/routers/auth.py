from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from database import get_db
from models.user import User

router = APIRouter(prefix="/api/auth", tags=["Auth"])
pwd = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


# --------------------------------------------------
# SIGNUP
# --------------------------------------------------
@router.post("/signup")
def signup(data: dict, db: Session = Depends(get_db)):

    # Check email
    if db.query(User).filter(User.email == data["email"]).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    # Accept role from frontend (student / admin)
    role = data.get("role", "student")

    user = User(
        full_name=data["full_name"],
        email=data["email"],
        password_hash=pwd.hash(data["password"]),
        role=role
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "user_id": user.id,
        "role": user.role
    }


# --------------------------------------------------
# LOGIN
# --------------------------------------------------
@router.post("/login")
def login(data: dict, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.email == data["email"]).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not pwd.verify(data["password"], user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "user_id": user.id,
        "role": user.role,
        "full_name": user.full_name
    }


# --------------------------------------------------
# GET CURRENT USER
# --------------------------------------------------
@router.get("/me/{user_id}")
def get_current_user(user_id: int, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role
    }


# --------------------------------------------------
def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db)
):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")

    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid auth scheme")

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")

        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        return user

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
