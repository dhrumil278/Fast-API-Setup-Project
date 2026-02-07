"""User sessions repository."""

from sqlalchemy.orm import Session

from app.models.user_sessions import UserSessions

from .base import BaseRepository


class UserSessionsRepository(BaseRepository[UserSessions]):
    """User sessions DB access."""

    def __init__(self, db: Session):
        super().__init__(UserSessions, db)

    def get_by_access_token(self, access_token: str) -> UserSessions | None:
        """Get user session by access token."""
        return self.get_by_field("access_token", access_token)
