
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Order, User, OrderStatus
from ..schemas import OrderCreate, OrderOut
from ..auth import get_current_user, require_role
from ..roles import Role
from ..websockets import manager

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/", response_model=OrderOut)
async def create_order(
    payload: OrderCreate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(Role.client))
):
    order = Order(
        title=payload.title,
        description=payload.description,
        amount=payload.amount,
        specialty=payload.specialty,
        preferred_gender=payload.preferred_gender or "any",
        client_id=user.id,
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    # Find matching workers
    workers = db.query(User).filter(User.role == Role.worker).all()
    worker_ids = []
    for w in workers:
        specs = [s for s in (w.specialties or '').split(',') if s]
        gender_ok = (order.preferred_gender == "any") or (w.gender == order.preferred_gender)
        spec_ok = (order.specialty is None) or (order.specialty in specs) or (order.specialty == "")
        if gender_ok and spec_ok:
            worker_ids.append(w.id)

    await manager.broadcast_to_workers(worker_ids, {
        "type": "new_order",
        "order_id": order.id,
        "title": order.title,
        "amount": order.amount,
        "specialty": order.specialty,
    })

    return order

@router.get("/", response_model=List[OrderOut])
def list_orders(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    q = db.query(Order)
    if user.role == Role.client:
        q = q.filter(Order.client_id == user.id)
    elif user.role == Role.worker:
        # Worker sees orders matching their specialties & gender
        specs = [s for s in (user.specialties or '').split(',') if s]
        q = q.filter(
            (Order.specialty.in_(specs)) | (Order.specialty.is_(None)) | (Order.specialty == "")
        )
        if user.gender != "any":
            q = q.filter((Order.preferred_gender == "any") | (Order.preferred_gender == user.gender))
    elif user.role == Role.admin:
        pass  # admin sees all
    return q.order_by(Order.id.desc()).all()
