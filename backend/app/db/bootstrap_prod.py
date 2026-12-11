"""Production Database Bootstrap Script

Idempotently creates the initial admin user and base fragrance categories
without inserting fake test orders, customers, or dummy WhatsApp leads.

Usage:
    python -m app.db.bootstrap_prod

Environment variables required:
    INITIAL_ADMIN_EMAIL
    INITIAL_ADMIN_PASSWORD
    INITIAL_ADMIN_FULL_NAME (optional)
"""

from __future__ import annotations

import os
import sys
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from passlib.hash import argon2
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import Base, get_engine
from app.models import Category, User, UserRole

if TYPE_CHECKING:
    pass


def _now_iso() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def create_admin_user(db: Session, email: str, password: str, full_name: str) -> User | None:
    """Create admin user if not exists. Returns the user if created or found."""
    existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if existing:
        print(f"[INFO] Admin user already exists: {email}")
        return existing

    hashed_password = argon2.hash(password)
    admin = User(
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
        role=UserRole.ADMIN,
        is_active=True,
        is_superuser=True,
        created_at=_now_iso(),
        updated_at=_now_iso(),
    )
    db.add(admin)
    try:
        db.flush()
        print(f"[SUCCESS] Created admin user: {email}")
        return admin
    except IntegrityError:
        db.rollback()
        existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
        print(f"[INFO] Admin user created by another process: {email}")
        return existing


def create_base_categories(db: Session) -> list[Category]:
    """Create base fragrance categories if not exist. Returns created/found categories."""
    categories_data = [
        {
            "name": "Fragancias Árabes",
            "slug": "fragancias-arabes",
            "description": "Fragancias auténticas árabes con notas orientales, oud, ámbar y especias",
            "gender": "UNISEX",
            "display_order": 1,
        },
        {
            "name": "Diseñador",
            "slug": "diseno",
            "description": "Perfumes de diseñador y casas de moda internacionales",
            "gender": "UNISEX",
            "display_order": 2,
        },
        {
            "name": "Nicho",
            "slug": "nicho",
            "description": "Perfumes de nicho y autor, ediciones limitadas y exclusivas",
            "gender": "UNISEX",
            "display_order": 3,
        },
        {
            "name": "Para Él",
            "slug": "para-el",
            "description": "Fragancias masculinas y unisex con carácter masculino",
            "gender": "MEN",
            "parent_slug": "fragancias-arabes",
            "display_order": 10,
        },
        {
            "name": "Para Ella",
            "slug": "para-ella",
            "description": "Fragancias femeninas y unisex con carácter femenino",
            "gender": "WOMEN",
            "parent_slug": "fragancias-arabes",
            "display_order": 20,
        },
        {
            "name": "Unisex",
            "slug": "unisex",
            "description": "Fragancias unisex para cualquier género",
            "gender": "UNISEX",
            "parent_slug": "fragancias-arabes",
            "display_order": 30,
        },
    ]

    created = []
    for cat_data in categories_data:
        parent_slug = cat_data.pop("parent_slug", None)
        parent = None
        if parent_slug:
            parent = db.execute(
                select(Category).where(Category.slug == parent_slug)
            ).scalar_one_or_none()

        existing = db.execute(
            select(Category).where(Category.slug == cat_data["slug"])
        ).scalar_one_or_none()
        if existing:
            print(f"[INFO] Category already exists: {cat_data['slug']}")
            created.append(existing)
            continue

        category = Category(
            **cat_data,
            parent_id=parent.id if parent else None,
            is_active=True,
            created_at=_now_iso(),
            updated_at=_now_iso(),
        )
        db.add(category)
        db.flush()
        print(f"[SUCCESS] Created category: {category.slug}")
        created.append(category)

    return created


def main() -> int:
    """Main bootstrap entrypoint. Returns exit code."""
    admin_email = os.environ.get("INITIAL_ADMIN_EMAIL") or os.environ.get("ADMIN_EMAIL")
    admin_password = os.environ.get("INITIAL_ADMIN_PASSWORD") or os.environ.get("ADMIN_PASSWORD")
    admin_full_name = os.environ.get("INITIAL_ADMIN_FULL_NAME") or os.environ.get(
        "ADMIN_FULL_NAME", "Admin User"
    )

    if not admin_email or not admin_password:
        print("[ERROR] INITIAL_ADMIN_EMAIL and INITIAL_ADMIN_PASSWORD must be set")
        print("       Set via environment variables or .env file")
        return 1

    if len(admin_password) < 12:
        print("[ERROR] ADMIN_PASSWORD must be at least 12 characters")
        return 1

    print("=" * 60)
    print("Perfumes EYE - Production Database Bootstrap")
    print("=" * 60)
    print(f"Admin email: {admin_email}")

    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    with Session(engine) as db:
        try:
            admin = create_admin_user(db, admin_email, admin_password, admin_full_name)
            if not admin:
                print("[ERROR] Failed to create/find admin user")
                return 1

            create_base_categories(db)
            db.commit()
            print("=" * 60)
            print("[SUCCESS] Production bootstrap completed successfully")
            print("=" * 60)
            return 0

        except Exception as e:
            db.rollback()
            print(f"[ERROR] Bootstrap failed: {e}")
            import traceback

            traceback.print_exc()
            return 1


if __name__ == "__main__":
    sys.exit(main())
