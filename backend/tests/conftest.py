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
os.environ["RATE_LIMIT_ENABLED"] = "false"

from app.db.session import Base, get_db
from app.main import app
from app.models import (
    Brand,
    Category,
    InventoryMovement,
    InventoryMovementType,
    Product,
    ProductVariant,
    Supplier,
    User,
    UserRole,
)

# Create SQLite test engine
test_engine = create_engine(
    "sqlite:///./test.db",
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=test_engine, expire_on_commit=False
)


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

        # Create inventory records for variants
        from app.models import Inventory

        inventory_data = [
            Inventory(
                variant_id=1,
                stock_on_hand=45,
                reserved_quantity=0,
                available_quantity=45,
                reorder_point=10,
                reorder_quantity=50,
                is_tracked=True,
                allow_backorder=False,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
            Inventory(
                variant_id=2,
                stock_on_hand=25,
                reserved_quantity=0,
                available_quantity=25,
                reorder_point=10,
                reorder_quantity=50,
                is_tracked=True,
                allow_backorder=False,
                created_at="2024-01-01T00:00:00Z",
                updated_at="2024-01-01T00:00:00Z",
            ),
        ]
        for inv in inventory_data:
            db.merge(inv)

        # Also create some SUPPLIER_STOCK and MADE_TO_ORDER variants for testing
        supplier_variant = ProductVariant(
            id=3,
            product_id=1,
            sku="LATT-SUPPLIER-100ML",
            name="100 ml (Supplier)",
            size_ml=100,
            price_mxn=199900,
            inventory_source="SUPPLIER_STOCK",
            stock_on_hand=0,
            lead_time_days=7,
            is_active=True,
            is_default=False,
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z",
        )
        db.merge(supplier_variant)

        mto_variant = ProductVariant(
            id=4,
            product_id=2,
            sku="DIOR-MTO-50ML",
            name="50 ml (Made to Order)",
            size_ml=50,
            price_mxn=349900,
            inventory_source="MADE_TO_ORDER",
            stock_on_hand=0,
            lead_time_days=14,
            is_active=True,
            is_default=False,
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z",
        )
        db.merge(mto_variant)

        # Create test admin user
        from passlib.hash import argon2

        admin_user = User(
            id=1,
            email="admin@perfumeseye.mx",
            hashed_password=argon2.hash("testpassword123"),
            full_name="Admin User",
            role=UserRole.ADMIN,
            is_active=True,
            is_superuser=True,
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z",
        )
        db.merge(admin_user)

        # Create test staff user
        staff_user = User(
            id=2,
            email="staff@perfumeseye.mx",
            hashed_password=argon2.hash("testpassword123"),
            full_name="Staff User",
            role=UserRole.STAFF,
            is_active=True,
            is_superuser=False,
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z",
        )
        db.merge(staff_user)

        # Create supplier
        supplier = Supplier(
            id=1,
            name="Fragrance Wholesale MX",
            slug="fragrance-wholesale-mx",
            contact_name="Juan Perez",
            contact_email="juan@fragrancewholesale.mx",
            contact_phone="+52 55 1234 5678",
            address="Av. Insurgentes Sur 123, CDMX",
            tax_id="FRW123456789",
            payment_terms="NET30",
            currency="MXN",
            is_active=True,
            is_preferred=True,
            notes="Main supplier for Arabian fragrances",
            created_at="2024-01-01T00:00:00Z",
            updated_at="2024-01-01T00:00:00Z",
        )
        db.merge(supplier)

        # Create inventory movement
        movement = InventoryMovement(
            id=1,
            variant_id=1,
            movement_type=InventoryMovementType.INBOUND,
            quantity_delta=50,
            stock_before=0,
            stock_after=50,
            unit_cost_mxn=80000,
            batch_code="BATCH-2024-001",
            supplier_id=1,
            actor_user_id=1,
            reference_number="PO-2024-001",
            notes="Initial stock receipt",
            is_reconciled=True,
            created_at="2024-01-01T00:00:00Z",
        )
        db.merge(movement)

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
    """Create a new database session for each test with transaction isolation."""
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
