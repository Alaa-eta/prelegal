"""Placeholder sign-in. Any email is accepted and no password is checked (PL-4)."""

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.db import connect

router = APIRouter(prefix="/api")


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=254, pattern=r"^[^@\s]+@[^@\s]+$")
    password: str = ""


class User(BaseModel):
    id: int
    email: str


@router.post("/login")
def login(body: LoginRequest) -> User:
    """Record the user if new and return them. Real authentication comes later."""
    email = body.email.strip().lower()
    with connect() as conn:
        conn.execute("INSERT OR IGNORE INTO users (email) VALUES (?)", (email,))
        row = conn.execute("SELECT id, email FROM users WHERE email = ?", (email,)).fetchone()
    return User(**row)
