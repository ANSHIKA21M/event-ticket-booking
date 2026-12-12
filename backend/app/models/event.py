from datetime import datetime

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.user import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True, index=True)  # DB-level uniqueness
    name: Mapped[str] = mapped_column(String(100))
    venue: Mapped[str] = mapped_column(String(100))
    category: Mapped[str] = mapped_column(String(100))
    starts_at: Mapped[datetime]  # naive UTC
    price: Mapped[int]  # whole currency units, never floats
    seats_available: Mapped[int]