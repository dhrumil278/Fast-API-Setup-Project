"""User repository."""

from sqlalchemy.orm import Session

from app.models.user import User

from .base import BaseRepository


class UserRepository(BaseRepository[User]):
    """User DB access."""

    def __init__(self, db: Session):
        super().__init__(User, db)

    def get_by_email(self, email: str, exclude_id: str | None = None) -> User | None:
        """Get user by email."""
        return self.get_by_field("email", email, exclude_id)
