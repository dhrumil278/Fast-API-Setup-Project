"""Initial seed logic. Tables are created here (not automatically by the DB)."""

from sqlalchemy.orm import Session

from app.db.base import Base
from app.db.session import engine


def init_db(db: Session) -> None:
    """Create tables and seed initial data."""
    Base.metadata.create_all(bind=engine)
