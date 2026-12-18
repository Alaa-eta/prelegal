from fastapi.testclient import TestClient

from app.db import connect
from app.main import app


def count_users() -> int:
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_login_accepts_any_email_and_records_user(client):
    response = client.post("/api/login", json={"email": "Ada@Example.com", "password": "anything"})
    assert response.status_code == 200
    assert response.json() == {"id": 1, "email": "ada@example.com"}
    assert count_users() == 1


def test_login_twice_returns_same_user(client):
    first = client.post("/api/login", json={"email": "ada@example.com"}).json()
    second = client.post("/api/login", json={"email": "ada@example.com"}).json()
    assert first == second
    assert count_users() == 1


def test_login_rejects_invalid_email(client):
    response = client.post("/api/login", json={"email": "not-an-email"})
    assert response.status_code == 422


def test_database_is_rebuilt_on_startup(client):
    client.post("/api/login", json={"email": "ada@example.com"})
    with TestClient(app):
        assert count_users() == 0
