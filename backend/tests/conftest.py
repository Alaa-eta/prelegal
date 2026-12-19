"""Point the app at a throwaway database and a fake frontend build before it is imported."""

import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

_tmp = Path(tempfile.mkdtemp())
_static = _tmp / "static"
(_static / "draft").mkdir(parents=True)
(_static / "index.html").write_text("login page")
(_static / "draft" / "index.html").write_text("draft page")
(_static / "404.html").write_text("not found page")

os.environ["PRELEGAL_DB_PATH"] = str(_tmp / "test.db")
os.environ["PRELEGAL_STATIC_DIR"] = str(_static)

from app.main import app  # noqa: E402


@pytest.fixture
def client():
    """A client whose lifespan rebuilds the database for each test."""
    with TestClient(app) as test_client:
        yield test_client
