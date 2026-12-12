import pytest
from fastapi.testclient import TestClient


def test_register_returns_201_without_password_hash(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={"email": "alice@example.com", "password": "StrongPassword123!"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alice@example.com"
    assert body["role"] == "user"
    assert "id" in body
    assert "password" not in body
    assert "password_hash" not in body


def test_register_duplicate_email_is_409(client):
    payload = {"email": "a@b.com", "password": "Password123!"}
    client.post("/api/auth/register", json=payload)
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "CONFLICT"


@pytest.mark.parametrize("payload", [
    {"email": "not-an-email", "password": "Password123!"},
    {"email": "a@b.com", "password": "short"},
    {"email": "a@b.com"},
])
def test_register_invalid_input_is_400(client, payload):
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


def test_client_cannot_choose_role(client):
    res = client.post("/api/auth/register",
                      json={"email": "a@b.com", "password": "Password123!", "role": "admin"})
    assert res.json()["role"] == "user"


def test_login_returns_token(client):
    client.post("/api/auth/register", json={"email": "a@b.com", "password": "Password123!"})
    res = client.post("/api/auth/login", json={"email": "a@b.com", "password": "Password123!"})
    assert res.status_code == 200
    assert res.json()["access_token"]


@pytest.mark.parametrize("email,password", [("a@b.com", "WrongPassword1!"), ("ghost@b.com", "Password123!")])
def test_login_with_bad_credentials_is_401(client, email, password):
    client.post("/api/auth/register", json={"email": "a@b.com", "password": "Password123!"})
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 401


def test_protected_route_without_token_is_401(client):
    assert client.get("/api/events").status_code == 401


def test_protected_route_with_garbage_token_is_401(client):
    res = client.get("/api/events", headers={"Authorization": "Bearer nonsense"})
    assert res.status_code == 401