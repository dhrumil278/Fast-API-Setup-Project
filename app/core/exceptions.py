"""Custom API exceptions. Raise these to get consistent error responses."""

from typing import Any, Dict, Optional


class AppException(Exception):
    """Base exception for all custom API errors."""

    def __init__(
        self,
        message: str = "An error occurred",
        status_code: int = 500,
        details: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        self.message = message
        self.status_code = status_code
        self.details = details
        self.headers = headers or {}
        super().__init__(message)


# --- 4xx Client errors ---


class BadRequestError(AppException):
    """400 Bad Request - invalid input, malformed request."""

    def __init__(self, message: str = "Bad request", details: Optional[Any] = None):
        super().__init__(message=message, status_code=400, details=details)


class UnauthorizedError(AppException):
    """401 Unauthorized - missing or invalid authentication."""

    def __init__(
        self,
        message: str = "Unauthorized",
        details: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        super().__init__(
            message=message, status_code=401, details=details, headers=headers
        )


class ForbiddenError(AppException):
    """403 Forbidden - authenticated but not allowed."""

    def __init__(self, message: str = "Forbidden", details: Optional[Any] = None):
        super().__init__(message=message, status_code=403, details=details)


class NotFoundError(AppException):
    """404 Not Found - resource does not exist."""

    def __init__(
        self, message: str = "Resource not found", details: Optional[Any] = None
    ):
        super().__init__(message=message, status_code=404, details=details)


class ConflictError(AppException):
    """409 Conflict - duplicate or conflicting state (e.g. email already exists)."""

    def __init__(self, message: str = "Conflict", details: Optional[Any] = None):
        super().__init__(message=message, status_code=409, details=details)


class UnprocessableEntityError(AppException):
    """422 Unprocessable Entity - validation/semantic error."""

    def __init__(
        self, message: str = "Unprocessable entity", details: Optional[Any] = None
    ):
        super().__init__(message=message, status_code=422, details=details)


# --- 5xx Server errors ---


class InternalServerError(AppException):
    """500 Internal Server Error."""

    def __init__(
        self, message: str = "Internal server error", details: Optional[Any] = None
    ):
        super().__init__(message=message, status_code=500, details=details)
