"""Standard API responses."""

from typing import Any, Optional


def success_response(
    data: Any = None,
    message: str = "Success",
    **kwargs: Any,
) -> dict[str, Any]:
    """Standard success response payload."""
    out: dict[str, Any] = {"success": True, "message": message, **kwargs}
    if data is not None:
        out["data"] = data
    return out


def error_response(
    message: str = "Error",
    details: Optional[Any] = None,
    **kwargs: Any,
) -> dict[str, Any]:
    """Standard error response payload."""
    out: dict[str, Any] = {"success": False, "message": message, **kwargs}
    if details is not None:
        out["details"] = details
    return out


def pagination_response(
    data: Any,
    message: str,
    total_pages: int,
    total_items: int,
    current_page: int,
    page_size: int,
) -> dict[str, Any]:
    """Pagination response payload."""
    return success_response(
        data=data,
        message=message,
        total_pages=total_pages,
        total_items=total_items,
        current_page=current_page,
        page_size=page_size,
    )
