"""Pagination utilities."""
from typing import Generic, TypeVar

from pydantic import BaseModel

from app.common.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

T = TypeVar("T")


class PageParams(BaseModel):
    """Pagination query params."""

    page: int = 1
    page_size: int = DEFAULT_PAGE_SIZE

    def limit(self) -> int:
        """Return limit (capped)."""
        return min(max(1, self.page_size), MAX_PAGE_SIZE)

    def offset(self) -> int:
        """Return offset."""
        return max(0, (self.page - 1) * self.limit())


class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated response wrapper."""

    items: list[T]
    total: int
    page: int
    page_size: int
    pages: int
