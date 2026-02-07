"""Auth API dependencies."""

from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.repositories.user_repository import UserRepository
from app.repositories.user_sessions_repository import UserSessionsRepository
from app.services.auth_service import AuthService


def get_auth_service(db: Annotated[Session, Depends(get_db)]) -> AuthService:
    """Dependency: auth service."""
    return AuthService(UserRepository(db), UserSessionsRepository(db))


def get_client_ip(request: Request) -> str:
    """Dependency: get client IP address."""
    return request.client.host


def get_user_agent(request: Request) -> str:
    """Dependency: get user agent."""
    return request.headers.get("User-Agent") or "Unknown"
