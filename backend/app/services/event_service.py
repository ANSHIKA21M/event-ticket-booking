from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError, ValidationError
from app.models.booking import Booking
from app.models.event import Event
from app.schemas.event import EventIn


def _ensure_code_free(db: Session, code: str, exclude_id: int | None = None) -> None:
    query = select(Event).where(Event.code == code)
    if exclude_id is not None:
        query = query.where(Event.id != exclude_id)  # an event may keep its own code
    if db.scalar(query):
        raise ConflictError(f"Event code '{code}' already exists")


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFoundError("Event not found")
    return event


def create_event(db: Session, data: EventIn) -> Event:
    _ensure_code_free(db, data.code)
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_upcoming(db: Session, now: datetime) -> list[Event]:
    query = select(Event).where(Event.starts_at > now).order_by(Event.starts_at)
    return list(db.scalars(query))


def search_events(
    db: Session, *, name=None, venue=None, category=None,
    date_from=None, date_to=None, min_price=None, max_price=None,
) -> list[Event]:
    if date_from and date_to and date_from > date_to:
        raise ValidationError("date_from must not be after date_to")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise ValidationError("min_price must not be greater than max_price")

    query = select(Event)
    if name:
        query = query.where(Event.name.ilike(f"%{name}%"))
    if venue:
        query = query.where(Event.venue.ilike(f"%{venue}%"))
    if category:
        query = query.where(func.lower(Event.category) == category.lower())
    if date_from:
        query = query.where(Event.starts_at >= date_from)
    if date_to:
        query = query.where(Event.starts_at <= date_to)
    if min_price is not None:
        query = query.where(Event.price >= min_price)
    if max_price is not None:
        query = query.where(Event.price <= max_price)
    return list(db.scalars(query.order_by(Event.starts_at)))


def update_event(db: Session, event_id: int, data: EventIn) -> Event:
    event = get_event(db, event_id)
    _ensure_code_free(db, data.code, exclude_id=event_id)
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event(db, event_id)
    db.execute(delete(Booking).where(Booking.event_id == event_id))
    db.delete(event)
    db.commit()


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    event = get_event(db, event_id)
    db.execute(
        update(Event).where(Event.id == event_id).values(seats_available=Event.seats_available + seats)
    )
    db.commit()
    db.refresh(event)
    return event