
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import User
from ..schemas import UserOut
from ..auth import require_role
from ..roles import Role

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), admin=Depends(require_role(Role.admin))):
    users = db.query(User).order_by(User.id.asc()).all()
    out = []
    for u in users:
        specs = [s for s in (u.specialties or "").split(",") if s]
        out.append(UserOut(id=u.id, username=u.username, role=u.role, gender=u.gender, specialties=specs))
    return out
