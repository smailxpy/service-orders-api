
# Service Orders API (FastAPI)

Implements:
- JWT auth with roles: `client`, `worker`, `admin`
- Fake payment integration (marks orders paid/canceled)
- WebSocket notifications:
  - Workers get notified on new matching orders
  - Clients get notified when their order status changes
- Order history with role-based filtering

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open docs at: http://127.0.0.1:8000/docs

## Default flow

1) Register users
- POST /auth/register  (role: client/worker/admin). Workers may include `specialties`.
2) Login to get JWT
- POST /auth/login
3) Client creates an order
- POST /orders/
4) Client pays (fake)
- POST /payments/pay  with simulate=success|cancel
5) Real-time
- Connect to `/ws/worker?token=...` and `/ws/client?token=...`
6) Order history
- GET /orders/  (filters by role)
7) Admin users list
- GET /admin/users  (admin only)
