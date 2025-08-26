
from sqlalchemy import Column, Integer, String, Float, Enum, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base
from .roles import Role

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False)
    gender = Column(String, default="any")  # "male" | "female" | "any"
    specialties = Column(String, default="")  # comma-separated for simplicity

    orders = relationship("Order", back_populates="client", foreign_keys="Order.client_id")

class OrderStatus(str):
    PENDING = "pending"
    PAID = "paid"
    CANCELED = "canceled"

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    amount = Column(Float, nullable=False)
    specialty = Column(String, nullable=True)  # e.g., plumber, electrician
    preferred_gender = Column(String, default="any")  # "male" | "female" | "any"
    status = Column(String, default=OrderStatus.PENDING)
    client_id = Column(Integer, ForeignKey("users.id"))
    assigned_worker_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("User", foreign_keys=[client_id], back_populates="orders")
