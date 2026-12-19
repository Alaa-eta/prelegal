"""Prelegal FastAPI app: JSON API under /api and the static frontend at /."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.auth import router as auth_router
from app.chat import router as chat_router
from app.db import reset_db
from app.saved import router as saved_router

STATIC_DIR = Path(os.environ.get("PRELEGAL_STATIC_DIR", "static"))


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    reset_db()
    yield


app = FastAPI(title="Prelegal", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(saved_router)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if STATIC_DIR.is_dir():
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="frontend")
