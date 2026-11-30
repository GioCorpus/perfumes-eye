import os
import sys
import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Set test environment BEFORE importing app
os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["ALEMBIC_FORCE_OFFLINE"] = "1"

from app.db.session import Base, get_db
from app.main import app
from app.models import Brand, Category, Product, ProductVariant

# Create SQLite test engine
test_engine = create_engine(
    "sqlite:///./test.db",
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create tables and seed test data once per test session."""
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    # Seed test data
    db = TestingSessionLocal()
    try:
        # Create brands
        brands_data = [
            Brand(
                id=1,
                name="Lattafa",
                slug="lattafa",
                description="Test",
                origin_type="ARABIAN",
                is_active=True,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
            Brand(
                id=2,
                name="Dior",
                slug="dior",
                description="Test",
                origin_type="DESIGNER",
                is_active=True,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
        ]
        for b in brands_data:
            db.merge(b)

        # Create categories - both parent and child
        cats_data = [
            Category(
                id=1,
                name="Fragancias Arabes",
                slug="fragancias-arabes",
                description="Test",
                gender="UNISEX",
                display_order=1,
                is_active=True,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
            Category(
                id=2,
                name="Clasicos Atemporales",
                slug="clasicos-atemporales",
                description="Test",
                parent_id=1,
                gender="UNISEX",
                display_order=1,
                is_active=True,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
        ]
        for c in cats_data:
            db.merge(c)

        # Create products
        products_data = [
            Product(
                id=1,
                name="Lattafa Asad",
                slug="lattafa-asad",
                short_description="Test",
                description="Test",
                brand_id=1,
                category_id=1,
                gender="MEN",
                olfactory_family="Oriental Woody",
                concentration="EDP",
                is_active=True,
                is_featured=True,
                is_new_arrival=False,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
            Product(
                id=2,
                name="Dior Sauvage",
                slug="dior-sauvage",
                short_description="Test",
                description="Test",
                brand_id=2,
                category_id=2,
                gender="MEN",
                olfactory_family="Aromatic Fougere",
                concentration="EDP",
                is_active=True,
                is_featured=True,
                is_new_arrival=False,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
        ]
        for p in products_data:
            db.merge(p)

        # Create variants
        variants_data = [
            ProductVariant(
                id=1,
                product_id=1,
                sku="LATT-LATASAD-50ML",
                name="50 ml",
                size_ml=50,
                price_mxn=129900,
                inventory_source="OWN_STOCK",
                stock_on_hand=45,
                is_active=True,
                is_default=True,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
            ProductVariant(
                id=2,
                product_id=2,
                sku="DIOR-DIOSAUV-60ML",
                name="60 ml",
                size_ml=60,
                price_mxn=289900,
                inventory_source="OWN_STOCK",
                stock_on_hand=25,
                is_active=True,
                is_default=True,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
        ]
        for v in variants_data:
            db.merge(v)

        db.commit()
    finally:
        db.close()

    yield

    # Cleanup - handle Windows file locking
    try:
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()
        time.sleep(0.1)
        if os.path.exists("test.db"):
            os.remove("test.db")
    except PermissionError:
        pass  # Ignore on Windows


@pytest.fixture
def db_session():
    """Create a new database session for each test."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """Create a test client with overridden database dependency."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
