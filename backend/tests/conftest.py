import pytest
from fastapi.testclient import TestClient

from app.core.security import hash_password
from app.main import create_app
from app.models.user import User
from tests.helpers import event_payload

PASSWORD = "Password123!"


@pytest.fixture
def client(tmp_path):
    # Fresh real SQLite file per test, deleted automatically by pytest
    app = create_app(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    with TestClient(app) as test_client:
        yield test_client


def _login_headers(client, email, role="user"):
    if role == "admin":
        db = client.app.state.SessionLocal()
        db.add(User(email=email, password_hash=hash_password(PASSWORD), role="admin"))
        db.commit()
        db.close()
    else:
        client.post("/api/auth/register", json={"email": email, "password": PASSWORD})
    token = client.post("/api/auth/login", json={"email": email, "password": PASSWORD}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin(client):
    return _login_headers(client, "admin@example.com", role="admin")


@pytest.fixture
def user(client):
    return _login_headers(client, "user@example.com")


@pytest.fixture
def other_user(client):
    return _login_headers(client, "other@example.com")


@pytest.fixture
def make_event(client, admin):
    def _make(**overrides):
        res = client.post("/api/events", json=event_payload(**overrides), headers=admin)
        assert res.status_code == 201, res.text
        return res.json()
    return _make