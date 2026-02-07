"""User sessions service."""

from typing import Any
from app.models import UserSessions
from app.repositories.user_sessions_repository import UserSessionsRepository


class UserSessionsService:
    """User sessions service."""

    def __init__(self, user_sessions_repo: UserSessionsRepository):
        self.user_sessions_repo = user_sessions_repo

    def create_session(self, **kwargs) -> UserSessions:
        """Create user session."""
        user_session = UserSessions(**kwargs)
        return self.user_sessions_repo.create(user_session)

    def get_session_by_access_token(self, access_token: str) -> UserSessions | None:
        """Get user session by access token."""
        return self.user_sessions_repo.get_by_access_token(access_token)

    def delete_all_sessions(self, user_id: str) -> None:
        """Delete all user sessions."""
        return self.user_sessions_repo.delete_many({"user_id": user_id})
