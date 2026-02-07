"""User business logic."""

from app.core.exceptions import ConflictError, InternalServerError, NotFoundError
from app.core.security import get_password_hash
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.utils.validators import normalize_email


class UserService:
    """User service."""

    def __init__(self, user_repo: UserRepository):
        self.user_repo = user_repo

    def get_by_id(self, user_id: str):
        """Get user by id."""
        user = self.user_repo.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        return user

    def get_by_email(self, email: str):
        """Get user by email."""
        email = normalize_email(email)
        return self.user_repo.get_by_email(email)

    def create(self, data: UserCreate):
        """Create user."""
        email = normalize_email(data.email)
        if self.user_repo.exists_by_email(email):
            raise ConflictError("Email already registered")
        from app.models.user import User
        from app.repositories.role_repository import RoleRepository

        role_repo = RoleRepository(self.user_repo.db)
        default_role = role_repo.get_by_name("user")
        if not default_role:
            raise InternalServerError("Default role not found")
        user = User(
            email=email,
            hashed_password=get_password_hash(data.password),
            full_name=data.full_name.strip(),
            role_id=default_role.id,
            is_active=True,
        )
        return self.user_repo.create(user)

    def update(self, user_id: str, data: UserUpdate):
        """Update user."""
        user = self.get_by_id(user_id)
        if data.full_name is not None:
            user.full_name = data.full_name.strip()
        if data.is_active is not None:
            user.is_active = data.is_active
        if data.password is not None:
            user.hashed_password = get_password_hash(data.password)
        return self.user_repo.update(user)

    def list_users(self, skip: int = 0, limit: int = 100):
        """List users with pagination."""
        return self.user_repo.get_all(skip=skip, limit=limit)
