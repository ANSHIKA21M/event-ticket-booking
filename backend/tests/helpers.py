from datetime import datetime, timedelta, timezone


def iso(days: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def event_payload(**overrides) -> dict:
    payload = {
        "code": "ROCK1", "name": "Rock Night", "venue": "Pune Arena",
        "category": "concert", "starts_at": iso(10), "price": 500, "seats_available": 5,
    }
    payload.update(overrides)
    return payload