from datetime import datetime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.event import Event
from app.models.user import Base


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    tickets: Mapped[int]
    total_price: Mapped[int]  # snapshot: price at booking time x tickets
    booked_at: Mapped[datetime]
    status: Mapped[str] = mapped_column(String(10), default="confirmed")

    event: Mapped[Event] = relationship()