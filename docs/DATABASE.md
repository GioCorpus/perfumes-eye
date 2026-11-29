# Configuración de Base de Datos

## PostgreSQL 16

### Especificaciones

| Parámetro | Valor |
|-----------|-------|
| Versión | 16 |
| Encoding | UTF-8 |
| Locale | es_MX.UTF-8 |
| Timezone | America/Mexico_City |
| Puerto | 5432 |

### Docker Compose

```yaml
services:
  db:
    image: postgres:16
    container_name: perfumes-eye-db
    restart: unless-stopped
    environment:
      POSTGRES_DB: perfumes_eye
      POSTGRES_USER: perfumes_eye
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - perfumes_eye_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U perfumes_eye -d perfumes_eye"]
      interval: 5s
      timeout: 5s
      retries: 10

volumes:
  perfumes_eye_data:
```

### Conexión

```
postgresql+psycopg://perfumes_eye:CHANGE_ME_LOCAL@localhost:5432/perfumes_eye
```

## SQLAlchemy 2.0

### Configuración del Engine

```python
# backend/app/db/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import NullPool

engine = create_engine(
    settings.DATABASE_URL,
    poolclass=NullPool if settings.APP_ENV == "test" else None,
    pool_pre_ping=True,
    echo=settings.APP_DEBUG,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

### Base Declarativa

```python
# backend/app/db/session.py
class Base(DeclarativeBase):
    pass
```

### Dependency Injection

```python
# backend/app/db/session.py
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## Alembic - Migraciones

### Configuración

```ini
# backend/alembic.ini
[alembic]
script_location = migrations
sqlalchemy.url = postgresql+psycopg://...
```

### Environment

```python
# backend/migrations/env.py
from app.core.config import settings
from app.db.session import Base

config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
target_metadata = Base.metadata
```

### Comandos Comunes

```bash
# Crear migración automática
alembic revision --autogenerate -m "descripción"

# Crear migración vacía
alembic revision -m "descripción"

# Aplicar migraciones
alembic upgrade head

# Revertir última migración
alembic downgrade -1

# Ver historial
alembic history

# Ver estado actual
alembic current
```

### Convenciones de Migración

- Un cambio lógico = una migración
- Nombres descriptivos: `add_user_table`, `add_email_index_to_users`
- Incluir `downgrade()` siempre que sea posible
- Probar migraciones en entorno de staging

## Esquema Inicial (M1)

En M1 no hay tablas de negocio. La base de datos se crea vacía lista para M4.

### Tablas Futuras (Referencia)

```sql
-- M4: Productos y Variantes
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    brand VARCHAR(100),
    category_id UUID REFERENCES categories(id),
    base_price NUMERIC(12, 2) NOT NULL,
    currency CHAR(3) DEFAULT 'MXN',
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

```sql
CREATE TABLE product_variants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id),
    sku VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255),
    size_ml INTEGER,
    concentration VARCHAR(50),
    price_adjustment NUMERIC(12, 2) DEFAULT 0,
    inventory_type VARCHAR(20) NOT NULL,
    supplier_id UUID REFERENCES suppliers(id),
    stock_quantity INTEGER DEFAULT 0,
    min_stock_level INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

```sql
-- M4: Proveedores
CREATE TABLE suppliers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    address TEXT,
    payment_terms VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

```sql
-- M6: Órdenes
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_number VARCHAR(30) UNIQUE NOT NULL,
    user_id UUID REFERENCES users(id),
    status VARCHAR(30) DEFAULT 'pending',
    subtotal NUMERIC(12, 2) NOT NULL,
    tax_amount NUMERIC(12, 2) NOT NULL,
    shipping_amount NUMERIC(12, 2) NOT NULL,
    total_amount NUMERIC(12, 2) NOT NULL,
    currency CHAR(3) DEFAULT 'MXN',
    shipping_address JSONB NOT NULL,
    billing_address JSONB,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID NOT NULL REFERENCES orders(id),
    product_variant_id UUID REFERENCES product_variants(id),
    product_name VARCHAR(255) NOT NULL,
    variant_name VARCHAR(255),
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(12, 2) NOT NULL,
    total_price NUMERIC(12, 2) NOT NULL,
    inventory_type_at_purchase VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Persistencia de Datos

### Volumen Docker

El volumen `perfumes_eye_data` asegura persistencia entre reinicios:

```bash
# Verificar persistencia
docker compose down
docker compose up -d
# Los datos siguen intactos
```

### Backup (Futuro)

```bash
# Backup
docker exec perfumes-eye-db pg_dump -U perfumes_eye perfumes_eye > backup.sql

# Restore
docker exec -i perfumes-eye-db psql -U perfumes_eye perfumes_eye < backup.sql
```

## Índices y Rendimiento

### Estrategia de Índices

1. **PK automáticos** - UUID con `gen_random_uuid()`
2. **FK indexados** - Todas las foreign keys
3. **Búsqueda frecuente** - Índices compuestos para queries comunes
4. **Partial indexes** - Para campos con valores nulos frecuentes

### Ejemplos (M4+)

```sql
-- Búsqueda por SKU
CREATE INDEX ix_products_sku ON products(sku);

-- Filtro por categoría y status
CREATE INDEX ix_products_category_status ON products(category_id, status);

-- Variantes activas por producto
CREATE INDEX ix_variants_product_active ON product_variants(product_id, is_active);

-- Órdenes por usuario y fecha
CREATE INDEX ix_orders_user_created ON orders(user_id, created_at DESC);
```

## Convenciones de Modelo SQLAlchemy

```python
# backend/app/models/base.py
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime, func
from uuid import uuid4
import uuid

class Base(DeclarativeBase):
    pass

class TimestampMixin:
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

class UUIDMixin:
    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )
```

## Testing con Base de Datos

### Configuración de Test

```python
# backend/tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base

TEST_DATABASE_URL = "postgresql+psycopg://perfumes_eye:postgres@localhost:5432/perfumes_eye_test"

@pytest.fixture(scope="session")
def engine():
    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)

@pytest.fixture
def db_session(engine):
    connection = engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    yield session
    session.close()
    transaction.rollback()
    connection.close()
```

## Variables de Entorno Requeridas

```env
POSTGRES_DB=perfumes_eye
POSTGRES_USER=perfumes_eye
POSTGRES_PASSWORD=CHANGE_ME_LOCAL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql+psycopg://perfumes_eye:CHANGE_ME_LOCAL@localhost:5432/perfumes_eye
```

## Troubleshooting

### Contenedor no inicia

```bash
# Ver logs
docker compose logs db

# Verificar healthcheck
docker inspect perfumes-eye-db | grep Health -A 10
```

### Conexión rechazada

```bash
# Verificar que PostgreSQL esté listo
docker exec perfumes-eye-db pg_isready -U perfumes_eye -d perfumes_eye

# Verificar puerto
netstat -an | grep 5432
```

### Migraciones fallan

```bash
# Ver estado
alembic current

# Ver historial
alembic history --verbose

# Resetear (solo desarrollo)
alembic downgrade base
alembic upgrade head
```