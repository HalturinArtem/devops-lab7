import os

import pytest
from fastapi.testclient import TestClient

# Settings are required on import. The actual tests use temporary SQLite.
os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "test")
os.environ.setdefault("DB_PASSWORD", "test")
os.environ.setdefault("DB_NAME", "test")

from user_backend.__main__ import app
from user_backend.db import Database
from user_backend.models.base import Base
import importlib
user_router = importlib.import_module("user_backend.routers.user")


@pytest.fixture
def client(tmp_path, monkeypatch):
    database = Database(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(database._engine)
    monkeypatch.setattr(user_router, "Database", lambda: database)
    with TestClient(app) as test_client:
        yield test_client
    database._engine.dispose()
