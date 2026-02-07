"""Role repository."""
from sqlalchemy.orm import Session

from app.models.role import Role

from .base import BaseRepository


class RoleRepository(BaseRepository[Role]):
    """Role DB access."""

    def __init__(self, db: Session):
        super().__init__(Role, db)

    def get_by_name(self, name: str) -> Role | None:
        """Get role by name."""
        return self.db.query(Role).filter(Role.name == name).first()
