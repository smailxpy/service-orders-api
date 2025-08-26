
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from .database import Base, engine, get_db
from .models import User
from .roles import Role
from .auth import get_current_user
from .websockets import manager
from .routers import auth as auth_router
from .routers import orders as orders_router
from .routers import admin as admin_router
from sqlalchemy.orm import Session
from fastapi import FastAPI


Base.metadata.create_all(bind=engine)

app = FastAPI(title="Service Orders API")

app.include_router(auth_router.router)
app.include_router(orders_router.router)
app.include_router(admin_router.router)

@app.get("/")
def root():
    return {"message": "Service Orders API is running correctly."}

@app.websocket("/ws/worker")
async def ws_worker(websocket: WebSocket, db: Session = Depends(get_db)):
    # Expect token in query params: ?token=...
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4401)
        return
    # Validate using the same get_current_user flow
    from fastapi.security.utils import get_authorization_scheme_param
    class FakeCred:  # adapt to dependency interface
        def __init__(self, token): self.credentials = token
    try:
        user = await _auth_user(FakeCred(token), db)
    except Exception:
        await websocket.close(code=4401)
        return
    if user.role != Role.worker:
        await websocket.close(code=4403)
        return
    await manager.connect(user.id, user.role, websocket)
    try:
        while True:
            # keep-alive / ignore incoming messages
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user.id, user.role)

@app.websocket("/ws/client")
async def ws_client(websocket: WebSocket, db: Session = Depends(get_db)):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4401)
        return
    class FakeCred:
        def __init__(self, token): self.credentials = token
    try:
        user = await _auth_user(FakeCred(token), db)
    except Exception:
        await websocket.close(code=4401)
        return
    if user.role != Role.client:
        await websocket.close(code=4403)
        return
    await manager.connect(user.id, user.role, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user.id, user.role)

# small helper to reuse sync dependency in ws
async def _auth_user(cred, db):
    from .auth import get_current_user
    return get_current_user(cred, db)

# Payments (fake)
from fastapi import APIRouter, HTTPException
from .schemas import PaymentRequest
from .models import Order, OrderStatus

payments = APIRouter(prefix="/payments", tags=["payments"])

@payments.post("/pay")
async def pay(req: PaymentRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.get(Order, req.order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    if user.role == Role.client and order.client_id != user.id and user.role != Role.admin:
        raise HTTPException(403, "Forbidden")
    if req.simulate not in {"success", "cancel"}:
        raise HTTPException(400, "simulate must be 'success' or 'cancel'")
    order.status = OrderStatus.PAID if req.simulate == "success" else OrderStatus.CANCELED
    db.add(order)
    db.commit()
    # notify client
    await manager.send_to_client(order.client_id, {
        "type": "payment_update",
        "order_id": order.id,
        "status": order.status
    })
    return {"order_id": order.id, "status": order.status}

app.include_router(payments)
