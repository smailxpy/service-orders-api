
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import User
from ..schemas import UserCreate, UserLogin, UserOut
from ..auth import hash_password, verify_password, create_access_token, get_current_user
from ..roles import Role

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    specialties_csv = ",".join(payload.specialties or [])
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        role=payload.role,
        gender=payload.gender or "any",
        specialties=specialties_csv,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_out(user)

@router.post("/login")
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return _user_out(user)

def _user_out(user: User) -> UserOut:
    specs = [s for s in (user.specialties or "").split(",") if s]
    return UserOut(id=user.id, username=user.username, role=user.role, gender=user.gender, specialties=specs)
