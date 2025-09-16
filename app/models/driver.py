from __future__ import annotations
import uuid
from datetime import datetime, date, timezone
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Date, Integer, Boolean, Text, DateTime
from ..extensions import db

class Driver(db.Model):
    __tablename__ = "drivers"
    dr_id: Mapped[uuid.UUID] = mapped_column(db.Uuid, primary_key=True, default=uuid.uuid4)
    dr_firstname: Mapped[str] = mapped_column(String(100), nullable=False)
    dr_lastname: Mapped[str] = mapped_column(String(100), nullable=False)
    dr_dateofbirth: Mapped[date] = mapped_column(Date, nullable=False)
    dr_experience: Mapped[int] = mapped_column(Integer, nullable=False)
    dr_state: Mapped[str] = mapped_column(String(2), nullable=False)  # e.g., "TX"
    dr_nighttimedriving: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dr_amazonexperience: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dr_schedule: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    dr_deposit: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dr_violations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    dr_cdl_key: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # local path or object key
    is_sold: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        db.Index("ix_drivers_state", "dr_state"),
        db.Index("ix_drivers_is_sold", "is_sold"),
        db.Index("ix_drivers_experience", "dr_experience"),
        db.Index("ix_drivers_state_sold", "dr_state", "is_sold"),
    )

    @property
    def full_name(self) -> str:
        return f"{self.dr_firstname} {self.dr_lastname}"
