from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db, get_now
from app.models.user import User
from app.schemas.event import BookIn, BookingOut
from app.services import booking_service

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book(
    event_id: int, body: BookIn,
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
    now: datetime = Depends(get_now),
):
    booking = booking_service.book_tickets(db, user, event_id, body.tickets, now)
    return BookingOut.from_booking(booking)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [BookingOut.from_booking(b) for b in booking_service.list_user_bookings(db, user)]


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(
    booking_id: int,
    user: User = Depends(get_current_user), db: Session = Depends(get_db),
    now: datetime = Depends(get_now),
):
    return BookingOut.from_booking(booking_service.cancel_booking(db, user, booking_id, now))