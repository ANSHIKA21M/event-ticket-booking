from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.clock import to_naive_utc
from app.core.deps import get_current_user, get_db, get_now, require_admin
from app.schemas.event import EventIn, EventOut, SeatsIn
from app.services import event_service

router = APIRouter(prefix="/api/events", tags=["events"], dependencies=[Depends(get_current_user)])


@router.post("", response_model=EventOut, status_code=201, dependencies=[Depends(require_admin)])
def create_event(body: EventIn, db: Session = Depends(get_db)):
    return event_service.create_event(db, body)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db), now: datetime = Depends(get_now)):
    return event_service.list_upcoming(db, now)


# NOTE: /search must be declared before /{event_id}, otherwise "search" is read as an id.
@router.get("/search", response_model=list[EventOut])
def search_events(
    name: str | None = None, venue: str | None = None, category: str | None = None,
    date_from: datetime | None = None, date_to: datetime | None = None,
    min_price: int | None = None, max_price: int | None = None,
    db: Session = Depends(get_db),
):
    return event_service.search_events(
        db, name=name, venue=venue, category=category,
        date_from=to_naive_utc(date_from) if date_from else None,
        date_to=to_naive_utc(date_to) if date_to else None,
        min_price=min_price, max_price=max_price,
    )


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(get_db)):
    return event_service.get_event(db, event_id)


@router.put("/{event_id}", response_model=EventOut, dependencies=[Depends(require_admin)])
def update_event(event_id: int, body: EventIn, db: Session = Depends(get_db)):
    return event_service.update_event(db, event_id, body)


@router.delete("/{event_id}", status_code=204, dependencies=[Depends(require_admin)])
def delete_event(event_id: int, db: Session = Depends(get_db)):
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=[Depends(require_admin)])
def add_seats(event_id: int, body: SeatsIn, db: Session = Depends(get_db)):
    return event_service.add_seats(db, event_id, body.seats)