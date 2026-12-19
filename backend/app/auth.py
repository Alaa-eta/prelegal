"""Sign up, sign in and sign out with email and password, kept in an HttpOnly session cookie."""

import hashlib
import hmac
import secrets
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field

from app.db import connect

router = APIRouter(prefix="/api")

SESSION_COOKIE = "prelegal_session"
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=254, pattern=EMAIL_PATTERN)
    password: str = Field(min_length=8, max_length=200)


class User(BaseModel):
    id: int
    email: str


def hash_password(password: str) -> str:
    """A salted scrypt hash stored as 'salt$hash' in hex."""
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt, digest = stored.split("$")
    candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1)
    return hmac.compare_digest(candidate.hex(), digest)


def start_session(response: Response, user_id: int) -> None:
    token = secrets.token_urlsafe(32)
    with connect() as conn:
        conn.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user_id))
    response.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="lax", path="/")


def current_user(prelegal_session: Annotated[str | None, Cookie()] = None) -> User:
    """The signed-in user from the session cookie, or 401."""
    with connect() as conn:
        row = conn.execute(
            "SELECT users.id, users.email FROM sessions JOIN users ON users.id = sessions.user_id "
            "WHERE sessions.token = ?",
            (prelegal_session or "",),
        ).fetchone()
    if row is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not signed in")
    return User(**row)


CurrentUser = Annotated[User, Depends(current_user)]


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(body: Credentials, response: Response) -> User:
    """Create an account and sign it in. 409 if the email is already registered."""
    email = body.email.strip().lower()
    try:
        with connect() as conn:
            cursor = conn.execute(
                "INSERT INTO users (email, password_hash) VALUES (?, ?)", (email, hash_password(body.password))
            )
    except sqlite3.IntegrityError:
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists")
    start_session(response, cursor.lastrowid)
    return User(id=cursor.lastrowid, email=email)


@router.post("/signin")
def signin(body: Credentials, response: Response) -> User:
    """Sign in with email and password. 401 on a wrong email or password."""
    email = body.email.strip().lower()
    with connect() as conn:
        row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    if row is None or not verify_password(body.password, row["password_hash"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    start_session(response, row["id"])
    return User(id=row["id"], email=email)


@router.post("/signout", status_code=status.HTTP_204_NO_CONTENT)
def signout(response: Response, prelegal_session: Annotated[str | None, Cookie()] = None) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (prelegal_session or "",))
    response.delete_cookie(SESSION_COOKIE, path="/")


@router.get("/me")
def me(user: CurrentUser) -> User:
    return user
