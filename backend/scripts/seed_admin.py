"""Script to seed the initial admin user."""

import sys
from datetime import UTC, datetime
from pathlib import Path

# Add backend to path so we can import app modules
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.core.security import get_password_hash  # noqa: E402
from app.db.session import get_session_local  # noqa: E402
from app.models import User, UserRole  # noqa: E402


def seed_admin() -> None:
    """Create admin user if it doesn't exist."""
    SessionLocal = get_session_local()
    db = SessionLocal()

    try:
        email = "admin@perfumeseye.com"
        password = "Admin2024!"
        role = UserRole.ADMIN

        # Check if admin already exists
        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"[INFO] Usuario admin ya existe: {email}")
            return

        # Hash the password using the project's method (Argon2id)
        hashed_password = get_password_hash(password)

        # Create admin user
        now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        admin = User(
            email=email,
            hashed_password=hashed_password,
            full_name="Admin User",
            role=role,
            is_active=True,
            is_superuser=True,
            created_at=now,
            updated_at=now,
        )

        db.add(admin)
        db.commit()
        print(f"[OK] Usuario admin creado: {email}")

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Error al crear admin: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_admin()
