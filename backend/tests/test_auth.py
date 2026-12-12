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