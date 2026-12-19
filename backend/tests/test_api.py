from fastapi.testclient import TestClient

from app.db import connect
from app.main import app

ADA = {"email": "Ada@Example.com", "password": "correct horse"}


def count(table: str) -> int:
    with connect() as conn:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_signup_creates_user_signs_in_and_hashes_password(client):
    response = client.post("/api/signup", json=ADA)
    assert response.status_code == 201
    assert response.json() == {"id": 1, "email": "ada@example.com"}
    assert "httponly" in response.headers["set-cookie"].lower()
    assert client.get("/api/me").json() == {"id": 1, "email": "ada@example.com"}
    with connect() as conn:
        stored = conn.execute("SELECT password_hash FROM users").fetchone()[0]
    assert ADA["password"] not in stored


def test_signup_twice_is_a_conflict(client):
    client.post("/api/signup", json=ADA)
    response = client.post("/api/signup", json={**ADA, "email": "ada@example.com"})
    assert response.status_code == 409
    assert count("users") == 1


def test_signup_validates_email_and_password(client):
    assert client.post("/api/signup", json={"email": "not-an-email", "password": "long enough"}).status_code == 422
    assert client.post("/api/signup", json={"email": "ada@example.com", "password": "short"}).status_code == 422


def test_signin_with_right_and_wrong_password(client):
    client.post("/api/signup", json=ADA)
    client.post("/api/signout")
    assert client.post("/api/signin", json={**ADA, "password": "wrong password"}).status_code == 401
    assert client.post("/api/signin", json={"email": "bob@example.com", "password": "whatever1"}).status_code == 401
    assert client.get("/api/me").status_code == 401
    assert client.post("/api/signin", json=ADA).json() == {"id": 1, "email": "ada@example.com"}
    assert client.get("/api/me").status_code == 200


def test_signout_ends_the_session(client):
    client.post("/api/signup", json=ADA)
    assert client.post("/api/signout").status_code == 204
    assert client.get("/api/me").status_code == 401
    assert count("sessions") == 0


def test_protected_endpoints_need_sign_in(client):
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/saved").status_code == 401
    assert client.post("/api/chat", json={"messages": [], "draft": {}}).status_code == 401


def test_database_is_rebuilt_on_startup(client):
    client.post("/api/signup", json=ADA)
    with TestClient(app):
        assert count("users") == 0
