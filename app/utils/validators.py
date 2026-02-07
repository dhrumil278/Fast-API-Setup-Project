"""Validation helpers."""
import re
from typing import Optional


def is_valid_email(value: str) -> bool:
    """Basic email format check."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, value)) if value else False


def normalize_email(email: str) -> str:
    """Normalize email (lowercase, strip)."""
    return email.strip().lower() if email else ""
