"""Permission checks."""
from app.common.constants import ROLE_ADMIN
from app.core.exceptions import ForbiddenError


def is_admin(role_name: str | None) -> bool:
    """Check if role is admin."""
    return role_name == ROLE_ADMIN


def require_admin(role_name: str | None) -> bool:
    """Require admin role. Raises if not admin."""
    if not is_admin(role_name):
        raise ForbiddenError("Admin access required")
    return True
