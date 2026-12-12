import pytest

from tests.helpers import event_payload, iso


def seats_left(client, headers, event_id):
    return client.get(f"/api/events/{event_id}", headers=headers).json()["seats_available"]


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def test_booking_reduces_seats_and_stores_total_price(client, user, make_event):
    event = make_event(price=500, seats_available=5)
    res = book(client, user, event["id"], 2)
    assert res.status_code == 201
    body = res.json()
    assert body["tickets"] == 2
    assert body["total_price"] == 1000
    assert body["status"] == "confirmed"
    assert seats_left(client, user, event["id"]) == 3


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", None])
def test_invalid_ticket_count_is_400_and_seats_unchanged(client, user, make_event, tickets):
    event = make_event(seats_available=5)
    assert book(client, user, event["id"], tickets).status_code == 400
    assert seats_left(client, user, event["id"]) == 5


def test_missing_ticket_count_is_400(client, user, make_event):
    event = make_event()
    res = client.post(f"/api/events/{event['id']}/book", json={}, headers=user)
    assert res.status_code == 400


def test_booking_more_than_available_is_400_and_seats_unchanged(client, user, make_event):
    event = make_event(seats_available=3)
    assert book(client, user, event["id"], 4).status_code == 400
    assert seats_left(client, user, event["id"]) == 3


def test_cannot_oversell_the_last_seats(client, user, other_user, make_event):
    event = make_event(seats_available=2)
    assert book(client, user, event["id"], 2).status_code == 201
    assert book(client, other_user, event["id"], 1).status_code == 400
    assert seats_left(client, user, event["id"]) == 0


def test_cannot_book_past_event(client, user, make_event):
    event = make_event(starts_at=iso(-1))
    assert book(client, user, event["id"], 1).status_code == 400


def test_booking_unknown_event_is_404(client, user):
    assert book(client, user, 999, 1).status_code == 404


def test_booking_requires_login(client, make_event):
    event = make_event()
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}).status_code == 401


def test_total_price_is_a_snapshot_when_price_changes_later(client, admin, user, make_event):
    event = make_event(price=500)
    book(client, user, event["id"], 2)
    client.put(f"/api/events/{event['id']}", json=event_payload(price=800), headers=admin)
    bookings = client.get("/api/bookings/me", headers=user).json()
    assert bookings[0]["total_price"] == 1000


def test_my_bookings_lists_only_my_own(client, user, other_user, make_event):
    event = make_event()
    book(client, user, event["id"], 1)
    book(client, other_user, event["id"], 2)
    mine = client.get("/api/bookings/me", headers=user).json()
    assert len(mine) == 1 and mine[0]["tickets"] == 1


def test_cancel_marks_cancelled_and_returns_seats(client, user, make_event):
    event = make_event(seats_available=5)
    booking = book(client, user, event["id"], 2).json()
    res = client.post(f"/api/bookings/{booking['id']}/cancel", headers=user)
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"
    assert seats_left(client, user, event["id"]) == 5


def test_cancel_by_another_user_is_403(client, user, other_user, make_event):
    event = make_event()
    booking = book(client, user, event["id"], 1).json()
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=other_user).status_code == 403


def test_cancelling_twice_is_409_and_seats_returned_once(client, user, make_event):
    event = make_event(seats_available=5)
    booking = book(client, user, event["id"], 2).json()
    client.post(f"/api/bookings/{booking['id']}/cancel", headers=user)
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=user).status_code == 409
    assert seats_left(client, user, event["id"]) == 5


def test_cannot_cancel_after_event_started(client, admin, user, make_event):
    event = make_event()
    booking = book(client, user, event["id"], 1).json()
    client.put(f"/api/events/{event['id']}", json=event_payload(starts_at=iso(-1)), headers=admin)
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=user).status_code == 400


def test_cancel_unknown_booking_is_404(client, user):
    assert client.post("/api/bookings/999/cancel", headers=user).status_code == 404