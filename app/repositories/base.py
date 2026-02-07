"""Generic CRUD repository."""

from typing import Any, Dict, Generic, TypeVar

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.db.base import Base
from app.utils.datetime import utc_now

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic CRUD operations."""

    def __init__(self, model: type[ModelType], db: Session):
        super().__init__()
        self.model = model
        self.db = db

    def get(self, id: str) -> ModelType | None:
        """Get by primary key."""
        return (
            self.db.query(self.model)
            .filter(self.model.id == id, self.model.is_deleted == False)
            .first()
        )

    def get_by_field(
        self, field: str, value: Any, exclude_id: str | None = None
    ) -> ModelType | None:
        """Get by field."""
        q = self.db.query(self.model).filter(
            getattr(self.model, field) == value, self.model.is_deleted == False
        )
        if exclude_id:
            q = q.filter(self.model.id != exclude_id)
        return q.first()

    def get_all(
        self, filter: dict[str, Any], skip: int = 0, limit: int = 100
    ) -> list[ModelType]:
        """Get list with pagination."""
        return list(
            self.db.query(self.model)
            .filter(
                self.model.is_deleted == False,
                **filter,
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def count(self, filter: dict[str, Any]) -> int:
        """Count total records."""
        return (
            self.db.query(self.model)
            .filter(self.model.is_deleted == False, **filter)
            .count()
        )

    def create(self, obj: ModelType) -> ModelType:
        """Create and return."""
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def update(self, filter: dict[str, Any], obj: Dict[str, Any]) -> ModelType:
        """Update and return."""
        query = self.db.query(self.model).filter(self.model.is_deleted == False)

        for key, value in filter.items():
            query = query.filter(getattr(self.model, key) == value)

        db_obj = query.first()

        if not db_obj:
            raise NotFoundError(f"{self.model.__name__} not found")

        for field, value in obj.items():
            setattr(db_obj, field, value)

        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def delete(self, filter: dict[str, Any]) -> None:
        """Delete."""
        query = self.db.query(self.model).filter(self.model.is_deleted == False)

        for key, value in filter.items():
            query = query.filter(getattr(self.model, key) == value)

        db_obj = query.first()

        if not db_obj:
            raise NotFoundError(f"{self.model.__name__} not found")
        db_obj.is_deleted = True
        db_obj.deleted_at = utc_now()
        self.db.commit()
        return db_obj

    def delete_many(self, filter: dict[str, Any]) -> int:
        """Soft-delete all rows matching the filter. Returns number of rows updated."""
        stmt = (
            update(self.model)
            .where(self.model.is_deleted == False)
            .values(is_deleted=True, deleted_at=utc_now())
        )
        for key, value in filter.items():
            stmt = stmt.where(getattr(self.model, key) == value)
        result = self.db.execute(stmt)
        self.db.commit()

        return result.rowcount
