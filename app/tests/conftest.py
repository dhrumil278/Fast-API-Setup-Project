"""Pytest fixtures."""
import os

import pytest
from fastapi.testclient import TestClient

# Use in-memory DB for tests (must set before app imports)
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory?")

from app.db.base import Base
from app.db.session import get_db, get_db_context
from app.db.init_db import init_db
from app.main import app

from app.db.session import engine, SessionLocal


def override_get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def db():
    """DB session for tests."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Test client with overridden DB."""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def client_with_seed(db):
    """Test client with DB and seeded admin."""
    with get_db_context() as session:
        init_db(session)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
