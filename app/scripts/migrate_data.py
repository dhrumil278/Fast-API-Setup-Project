"""One-off data migration script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import get_db_context


def main():
    """Placeholder for custom migrations."""
    with get_db_context() as db:
        # Example: update or migrate data
        pass
    print("Migration complete.")


if __name__ == "__main__":
    main()
