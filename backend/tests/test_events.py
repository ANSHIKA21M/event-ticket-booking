from tests.helpers import event_payload, iso


def test_admin_creates_event_and_code_is_uppercased(client, admin):
    res = client.post("/api/events", json=event_payload(code="rock1"), headers=admin)
    assert res.status_code == 201
    assert res.json()["code"] == "ROCK1"


def test_regular_user_cannot_create_event(client, user):
    res = client.post("/api/events", json=event_payload(), headers=user)
    assert res.status_code == 403


def test_duplicate_event_code_is_409_even_with_different_case(client, admin, make_event):
    make_event(code="ROCK1")
    res = client.post("/api/events", json=event_payload(code="rock1", name="Other"), headers=admin)
    assert res.status_code == 409


def test_event_with_missing_fields_is_400(client, admin):
    res = client.post("/api/events", json={"name": "Only a name"}, headers=admin)
    assert res.status_code == 400


def test_list_shows_only_upcoming_events_sorted_by_date(client, user, make_event):
    make_event(code="LATER", starts_at=iso(20))
    make_event(code="SOON", starts_at=iso(5))
    make_event(code="PAST", starts_at=iso(-3))
    codes = [e["code"] for e in client.get("/api/events", headers=user).json()]
    assert codes == ["SOON", "LATER"]


def test_admin_updates_event(client, admin, make_event):
    event = make_event()
    res = client.put(f"/api/events/{event['id']}", json=event_payload(name="Renamed"), headers=admin)
    assert res.status_code == 200
    assert res.json()["name"] == "Renamed"  # keeping its own code is allowed


def test_update_to_another_events_code_is_409(client, admin, make_event):
    make_event(code="A1")
    second = make_event(code="B2")
    res = client.put(f"/api/events/{second['id']}", json=event_payload(code="A1"), headers=admin)
    assert res.status_code == 409


def test_update_unknown_event_is_404(client, admin):
    assert client.put("/api/events/999", json=event_payload(), headers=admin).status_code == 404


def test_admin_deletes_event(client, admin, make_event):
    event = make_event()
    assert client.delete(f"/api/events/{event['id']}", headers=admin).status_code == 204
    assert client.get(f"/api/events/{event['id']}", headers=admin).status_code == 404


def test_user_cannot_delete_event(client, user, make_event):
    event = make_event()
    assert client.delete(f"/api/events/{event['id']}", headers=user).status_code == 403


def test_search_by_name_venue_category(client, user, make_event):
    make_event(code="A", name="Rock Night", venue="Pune Arena", category="concert")
    make_event(code="B", name="PyCon", venue="Mumbai Hall", category="conference")
    by_name = client.get("/api/events/search", params={"name": "rock"}, headers=user).json()
    by_venue = client.get("/api/events/search", params={"venue": "mumbai"}, headers=user).json()
    by_category = client.get("/api/events/search", params={"category": "CONFERENCE"}, headers=user).json()
    assert [e["code"] for e in by_name] == ["A"]
    assert [e["code"] for e in by_venue] == ["B"]
    assert [e["code"] for e in by_category] == ["B"]


def test_search_by_price_range_and_combination(client, user, make_event):
    make_event(code="CHEAP", price=100, category="concert")
    make_event(code="MID", price=500, category="concert")
    make_event(code="PRICEY", price=900, category="sports")
    res = client.get("/api/events/search", params={"min_price": 200, "max_price": 1000, "category": "concert"}, headers=user)
    assert [e["code"] for e in res.json()] == ["MID"]


def test_search_by_date_range(client, user, make_event):
    make_event(code="NEAR", starts_at=iso(2))
    make_event(code="FAR", starts_at=iso(40))
    res = client.get("/api/events/search", params={"date_from": iso(30)[:10], "date_to": iso(50)[:10]}, headers=user)
    assert [e["code"] for e in res.json()] == ["FAR"]


def test_search_with_inverted_ranges_is_400(client, user):
    assert client.get("/api/events/search", params={"min_price": 900, "max_price": 100}, headers=user).status_code == 400
    assert client.get("/api/events/search", params={"date_from": "2030-01-02", "date_to": "2030-01-01"}, headers=user).status_code == 400


def test_admin_adds_seats(client, admin, make_event):
    event = make_event(seats_available=5)
    res = client.post(f"/api/events/{event['id']}/add-seats", json={"seats": 50}, headers=admin)
    assert res.status_code == 200
    assert res.json()["seats_available"] == 55


def test_add_seats_rejects_invalid_values_and_non_admins(client, admin, user, make_event):
    event = make_event()
    url = f"/api/events/{event['id']}/add-seats"
    assert client.post(url, json={"seats": 0}, headers=admin).status_code == 400
    assert client.post(url, json={"seats": 2.5}, headers=admin).status_code == 400
    assert client.post(url, json={"seats": 10}, headers=user).status_code == 403