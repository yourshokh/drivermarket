from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4, UUID as _UUID
from enum import Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime
from werkzeug.security import check_password_hash
from flask_login import UserMixin
from ..extensions import db

class RoleEnum(str, Enum):
    customer = "customer"
    admin = "admin"
    superuser = "superuser"

class User(db.Model, UserMixin):
    __tablename__ = "users"
    id: Mapped[_UUID] = mapped_column(db.Uuid, primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[RoleEnum] = mapped_column(db.Enum(RoleEnum), default=RoleEnum.customer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    profile: Mapped["CustomerProfile"] = relationship(back_populates="user", uselist=False)

    # Flask-Login
    def get_id(self) -> str:
        return str(self.id)

    def verify_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, ForeignKey

class CustomerProfile(db.Model):
    __tablename__ = "customer_profiles"
    user_id: Mapped[_UUID] = mapped_column(db.Uuid, ForeignKey("users.id"), primary_key=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(150))
    phone: Mapped[Optional[str]] = mapped_column(String(50))
    company: Mapped[Optional[str]] = mapped_column(String(150))

    user: Mapped["User"] = relationship(back_populates="profile")
