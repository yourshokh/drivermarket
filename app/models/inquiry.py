from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID as _UUID, uuid4
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, DateTime, ForeignKey
from ..extensions import db

class Inquiry(db.Model):
    __tablename__ = "inquiries"
    id: Mapped[_UUID] = mapped_column(db.Uuid, primary_key=True, default=uuid4)
    driver_id: Mapped[_UUID] = mapped_column(db.Uuid, ForeignKey("drivers.dr_id"), nullable=False, index=True)
    user_id: Mapped[Optional[_UUID]] = mapped_column(db.Uuid, ForeignKey("users.id"), nullable=True, index=True)

    contact_name: Mapped[str] = mapped_column(String(120), nullable=False)
    contact_email: Mapped[str] = mapped_column(String(120), nullable=False)
    contact_phone: Mapped[Optional[str]] = mapped_column(String(50))
    message: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    driver = relationship("Driver")
