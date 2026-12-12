from datetime import datetime
from typing import Annotated

from pydantic import (
    AfterValidator, BaseModel, ConfigDict, Field, StrictInt, StringConstraints, field_validator,
)

from app.core.clock import to_naive_utc
from app.schemas.common import UtcDateTime

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class EventIn(BaseModel):
    code: Text
    name: Text
    venue: Text
    category: Text
    starts_at: Annotated[datetime, AfterValidator(to_naive_utc)]
    price: StrictInt = Field(ge=0)
    seats_available: StrictInt = Field(ge=0)

    @field_validator("code")
    @classmethod
    def uppercase_code(cls, value: str) -> str:
        return value.upper()


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: UtcDateTime
    price: int
    seats_available: int


class SeatsIn(BaseModel):
    seats: StrictInt = Field(gt=0)  # StrictInt rejects "2" and 1.5


class BookIn(BaseModel):
    tickets: StrictInt = Field(ge=1)


class BookingOut(BaseModel):
    id: int
    event_id: int
    event_name: str
    event_starts_at: UtcDateTime
    tickets: int
    total_price: int
    booked_at: UtcDateTime
    status: str

    @classmethod
    def from_booking(cls, b) -> "BookingOut":
        return cls(
            id=b.id, event_id=b.event_id, event_name=b.event.name,
            event_starts_at=b.event.starts_at, tickets=b.tickets,
            total_price=b.total_price, booked_at=b.booked_at, status=b.status,
        )