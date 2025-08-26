
from pydantic import BaseModel, Field
from typing import Optional, List
from .roles import Role

# Auth
class UserCreate(BaseModel):
    username: str = Field(min_length=3)
    password: str = Field(min_length=4)
    role: Role
    gender: Optional[str] = "any"
    specialties: Optional[List[str]] = []  # only for workers

class UserLogin(BaseModel):
    username: str
    password: str

class UserOut(BaseModel):
    id: int
    username: str
    role: Role
    gender: str
    specialties: list[str]

    class Config:
        from_attributes = True

# Orders
class OrderCreate(BaseModel):
    title: str
    description: Optional[str] = None
    amount: float
    specialty: Optional[str] = None
    preferred_gender: Optional[str] = "any"

class OrderOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    amount: float
    specialty: Optional[str]
    preferred_gender: str
    status: str
    client_id: int
    assigned_worker_id: Optional[int]

    class Config:
        from_attributes = True

# Payments
class PaymentRequest(BaseModel):
    order_id: int
    simulate: str  # "success" or "cancel"
