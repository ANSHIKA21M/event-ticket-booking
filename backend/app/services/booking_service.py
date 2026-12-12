from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


def book_tickets(db: Session, user: User, event_id: int, tickets: int, now: datetime) -> Booking:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFoundError("Event not found")
    if event.starts_at <= now:
        raise ValidationError("This event has already started")
    if tickets > event.seats_available:
        raise ValidationError(f"Only {event.seats_available} seat(s) available")

    # Atomic conditional update: the database itself refuses to oversell,
    # even if two requests arrive at the same moment.
    result = db.execute(
        update(Event)
        .where(Event.id == event_id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount != 1:
        db.rollback()
        raise ConflictError("Seats were just taken, please try again")

    booking = Booking(
        user_id=user.id, event_id=event.id, tickets=tickets,
        total_price=event.price * tickets,  # price snapshot
        booked_at=now, status="confirmed",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def list_user_bookings(db: Session, user: User) -> list[Booking]:
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.booked_at.desc())
    return list(db.scalars(query))


def cancel_booking(db: Session, user: User, booking_id: int, now: datetime) -> Booking:
    booking = db.get(Booking, booking_id)
    if booking is None:
        raise NotFoundError("Booking not found")
    if booking.user_id != user.id:
        raise ForbiddenError("You can only cancel your own bookings")
    if booking.status == "cancelled":
        raise ConflictError("Booking is already cancelled")
    if booking.event.starts_at <= now:
        raise ValidationError("Cannot cancel after the event has started")

    booking.status = "cancelled"
    db.execute(
        update(Event).where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()  # status change and seat return happen in one transaction
    db.refresh(booking)
    return booking