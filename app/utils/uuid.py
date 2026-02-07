"""UUID utilities."""
import uuid


def generate_uuid() -> uuid.UUID:
    """Generate a new UUID4."""
    return uuid.uuid4()


def uuid_to_str(value: uuid.UUID | None) -> str | None:
    """Convert UUID to string."""
    return str(value) if value else None
