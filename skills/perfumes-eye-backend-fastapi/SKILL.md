---
name: perfumes-eye-backend-fastapi
description: Step-by-step recipe for adding backend modules with transactional safety, inventory concurrency, and test standards
---

# Perfumes EYE Backend FastAPI Skill

## When to Use
- Implementing any new backend feature (API, service, repository, model)
- Adding database migrations
- Writing backend tests
- Reviewing backend PRs for compliance

## When NOT to Use
- Frontend work (use `perfumes-eye-frontend-luxury`)
- Architectural decisions (use `perfumes-eye-architect`)
- Milestone verification (use `perfumes-eye-milestone-gatekeeper`)

## Non-Negotiable Rules

### 1. Layer Separation (Enforced by Import Direction)
```
models/          ← Base (no imports from other layers)
schemas/         ← imports models (enums only)
repositories/    ← imports models, schemas
services/        ← imports repositories, schemas, models (enums)
endpoints/       ← imports services, schemas
```
- **Never** import `services/` in `repositories/`
- **Never** import `endpoints/` in `services/` or `repositories/`
- **Never** write raw SQL in services — use repository methods

### 2. Transactional Concurrency Safety
- **Inventory reservations**: Use `SELECT ... FOR UPDATE` via `with_for_update()` in repository
- **Order creation**: Wrap in single DB transaction (service method)
- **Idempotent payment webhooks**: Use `INSERT ... ON CONFLICT DO NOTHING` on `payment_intent_id` + `SELECT FOR UPDATE` on order
- **Cart operations**: `CartRepository` methods flush but don't commit; service controls transaction boundary

### 3. Database Conventions
- **Migrations**: Always `alembic revision --autogenerate -m "description"` — never manual SQL
- **Naming**: Tables `snake_case` plural, columns `snake_case`, PK `id`, FK `{table}_id`
- **Indexes**: Explicit in `__table_args__` for query patterns
- **Enums**: Python `enum.Enum` + `SQLEnum` in model, `use_enum_values=True` in schema
- **Timestamps**: ISO strings (`datetime.now(UTC).isoformat()`) stored as `String(30)`

### 4. Testing Standards (HTTPX + ASGITransport)
```python
# conftest.py pattern — already established
@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
```
- Use `TestClient` for sync tests, `AsyncClient(transport=ASGITransport(app=app))` for async
- Seed data in `conftest.py` session-scoped fixture
- Each test gets transaction-rolled-back session via `db_session` fixture

### 5. Error Handling
- **Domain errors**: Custom exceptions in `services/` (e.g., `CartValidationError`)
- **Endpoints**: Catch service exceptions → `HTTPException` with structured detail
- **Validation**: Pydantic on request, domain validation in service
- **409 Conflict** for business rule violations (stock, duplicate, state)

### 6. Ruff Compliance (pyproject.toml)
- `target-version = "py312"`, `line-length = 100`
- `select = ["E", "F", "I", "UP", "W"]`, `ignore = ["E501", "UP006", "UP007"]`
- Format: double quotes, 4-space indent

---

## Step-by-Step Workflow: New Module

### 1. Create Model (`backend/app/models/<name>.py`)
```python
from __future__ import annotations
import enum
from sqlalchemy import Enum as SQLEnum, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.session import Base

class MyStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"

class MyModel(Base):
    __tablename__ = "my_models"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[MyStatus] = mapped_column(SQLEnum(MyStatus), default=MyStatus.ACTIVE)
    created_at: Mapped[str] = mapped_column(String(30), nullable=False)
    # relationships, indexes in __table_args__
```

### 2. Export Model (`backend/app/models/__init__.py`)
```python
from app.models.my_model import MyModel, MyStatus
__all__ = [..., "MyModel", "MyStatus"]
```

### 3. Generate Migration
```bash
cd backend
.venv\Scripts\Activate.ps1
alembic revision --autogenerate -m "add_my_model"
# Review generated file in migrations/versions/
alembic upgrade head
```

### 4. Create Schemas (`backend/app/schemas/<name>.py`)
```python
from pydantic import BaseModel, ConfigDict, Field
from app.models.my_model import MyStatus

class MyModelRead(BaseModel):
    id: int
    name: str
    status: MyStatus
    created_at: datetime
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)

class MyModelCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
```

### 5. Create Repository (`backend/app/repositories/<name>.py`)
```python
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import MyModel

class MyRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, id: int) -> Optional[MyModel]:
        return self.db.get(MyModel, id)

    def list_all(self) -> list[MyModel]:
        return self.db.execute(select(MyModel)).scalars().all()

    def create(self, name: str) -> MyModel:
        now = datetime.now(UTC).isoformat()
        obj = MyModel(name=name, status=MyStatus.ACTIVE, created_at=now)
        self.db.add(obj)
        self.db.flush()
        self.db.refresh(obj)
        return obj

    # FOR UPDATE example for concurrency:
    def lock_for_update(self, id: int) -> Optional[MyModel]:
        stmt = select(MyModel).where(MyModel.id == id).with_for_update()
        return self.db.execute(stmt).scalar_one_or_none()
```

### 6. Create Service (`backend/app/services/<name>.py`)
```python
from typing import Optional
from sqlalchemy.orm import Session
from app.repositories import MyRepository
from app.schemas.my_model import MyModelCreate, MyModelRead

class MyService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = MyRepository(db)

    def create(self, data: MyModelCreate) -> MyModelRead:
        obj = self.repo.create(data.name)
        return MyModelRead.model_validate(obj)

    def get(self, id: int) -> Optional[MyModelRead]:
        obj = self.repo.get_by_id(id)
        return MyModelRead.model_validate(obj) if obj else None
```

### 7. Create Endpoint (`backend/app/api/v1/endpoints/<name>.py`)
```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.my_model import MyModelCreate, MyModelRead
from app.services import MyService

router = APIRouter(prefix="/my-models", tags=["my-models"])

def get_my_service(db: Session = Depends(get_db)) -> MyService:
    return MyService(db)

@router.post("", response_model=MyModelRead, status_code=status.HTTP_201_CREATED)
def create_my_model(data: MyModelCreate, service: MyService = Depends(get_my_service)):
    return service.create(data)

@router.get("/{id}", response_model=MyModelRead)
def get_my_model(id: int, service: MyService = Depends(get_my_service)):
    obj = service.get(id)
    if not obj:
        raise HTTPException(status_code=404, detail="Not found")
    return obj
```

### 8. Register Router (`backend/app/api/v1/router.py`)
```python
from app.api.v1.endpoints import my_models
api_router.include_router(my_models.router)
```

### 9. Write Tests (`backend/tests/test_<name>.py`)
```python
from fastapi.testclient import TestClient

class TestMyModel:
    def test_create(self, client: TestClient):
        resp = client.post("/api/v1/my-models", json={"name": "Test"})
        assert resp.status_code == 201
        assert resp.json()["name"] == "Test"
```

## Verification Checklist

```bash
cd backend
.venv\Scripts\Activate.ps1

# Lint & Format
ruff check .
ruff format --check .

# Migration
alembic revision --autogenerate -m "description"
alembic upgrade head
alembic current  # verify head

# Tests
pytest tests/test_<name>.py -v
pytest tests/ -v  # full suite, no regressions

# Coverage (optional)
pytest --cov=app --cov-report=term-missing
```