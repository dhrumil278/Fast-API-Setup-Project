from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_token
from app.db.session import get_db
from app.repositories.user_repository import UserRepository

BEARER_HEADERS = {"WWW-Authenticate": "Bearer"}
security = HTTPBearer(auto_error=False)


def get_current_user_id(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(security)],
    db: Annotated[Session, Depends(get_db)],
) -> str:
    """Dependency: require valid JWT and return user id."""
    if not credentials:
        raise UnauthorizedError("Not authenticated", headers=BEARER_HEADERS)
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise UnauthorizedError("Invalid or expired token", headers=BEARER_HEADERS)
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError("Invalid token", headers=BEARER_HEADERS)
    return user_id


def get_current_user(
    user_id: Annotated[str, Depends(get_current_user_id)],
    db: Annotated[Session, Depends(get_db)],
):
    """Dependency: return current user model."""
    user_repo = UserRepository(db)
    user = user_repo.get(user_id)
    if not user:
        raise UnauthorizedError("User not found", headers=BEARER_HEADERS)
    if not user.is_active:
        raise ForbiddenError("Account is inactive")
    return user
