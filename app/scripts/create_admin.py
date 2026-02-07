"""Create admin user (one-off script)."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.common.constants import ROLE_ADMIN
from app.core.security import get_password_hash
from app.db.session import get_db_context
from app.models.role import Role
from app.models.user import User


def main():
    email = os.environ.get("ADMIN_EMAIL", "admin@example.com")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    with get_db_context() as db:
        if db.query(User).filter(User.email == email).first():
            print(f"User {email} already exists.")
            return
        role = db.query(Role).filter(Role.name == ROLE_ADMIN).first()
        if not role:
            print("Admin role not found. Run init_db first.")
            return
        user = User(
            email=email,
            hashed_password=get_password_hash(password),
            full_name="Admin",
            role_id=role.id,
            is_active=True,
        )
        db.add(user)
    print(f"Admin created: {email}")


if __name__ == "__main__":
    main()
