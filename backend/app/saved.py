"""Each user's saved documents: the draft and the conversation that produced it."""

import json

from fastapi import APIRouter, HTTPException, status

from app.auth import CurrentUser
from app.db import connect
from app.documents import DOCUMENTS

router = APIRouter(prefix="/api/saved")


def save_draft(user_id: int, saved_id: int | None, draft: dict, messages: list[dict]) -> int:
    """Insert a new saved document, or update the user's existing one; return its id."""
    values = (draft["documentId"], json.dumps(draft), json.dumps(messages))
    with connect() as conn:
        if saved_id is None:
            cursor = conn.execute(
                "INSERT INTO saved_drafts (user_id, document_id, draft, messages) VALUES (?, ?, ?, ?)",
                (user_id, *values),
            )
            return cursor.lastrowid
        cursor = conn.execute(
            "UPDATE saved_drafts SET document_id = ?, draft = ?, messages = ?, updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') "
            "WHERE id = ? AND user_id = ?",
            (*values, saved_id, user_id),
        )
    if cursor.rowcount == 0:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return saved_id


def summary(row) -> dict:
    """What the My documents list shows for one saved document."""
    draft = json.loads(row["draft"])
    companies = [p["company"] for p in draft["parties"] if p["company"].strip()]
    return {
        "id": row["id"],
        "documentName": DOCUMENTS[row["document_id"]].name,
        "parties": companies,
        "createdAt": row["created_at"],
        "updatedAt": row["updated_at"],
    }


@router.get("")
def list_saved(user: CurrentUser) -> list[dict]:
    """The user's documents, most recently updated first."""
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM saved_drafts WHERE user_id = ? ORDER BY updated_at DESC, id DESC", (user.id,)
        ).fetchall()
    return [summary(row) for row in rows]


@router.get("/{saved_id}")
def get_saved(saved_id: int, user: CurrentUser) -> dict:
    """One of the user's documents with its draft and conversation, to resume it."""
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM saved_drafts WHERE id = ? AND user_id = ?", (saved_id, user.id)
        ).fetchone()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Document not found")
    return {**summary(row), "draft": json.loads(row["draft"]), "messages": json.loads(row["messages"])}
