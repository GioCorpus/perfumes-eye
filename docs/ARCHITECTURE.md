# Arquitectura del Sistema

## Visión General

Perfumes EYE implementa una arquitectura de **monolito modular** con separación clara entre frontend y backend, comunicándose mediante API REST versionada.

## Diagrama de Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT APPLICATION                         │
│                    (Desktop · Mobile · Tablet)                    │
│                         React + TypeScript                         │
│                          Vite · Tailwind                           │
│                        React Router v6                             │
└─────────────────────────────┬─────────────────────────────────────┘
                              │ HTTP / JSON · REST API
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       FASTAPI BACKEND                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │   Core &     │  │   API v1     │  │   Services           │  │
│  │   Config     │  │   (Routes)   │  │   (Business Logic)   │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Repositories│  │   Schemas    │  │   Security           │  │
│  │  (Data Access)│ │  (Pydantic)  │  │   (Auth, CORS)       │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────┬─────────────────────────────────────┘
                              │ SQLAlchemy 2
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        POSTGRESQL 16                             │
│                      Persistencia Principal                       │
└─────────────────────────────────────────────────────────────────┘
```

## Frontend (React + TypeScript)

### Estructura de Directorios

```
frontend/src/
├── app/              # Configuración de la aplicación
├── assets/           # Recursos estáticos (imágenes, fuentes)
├── components/       # Componentes UI reutilizables
├── config/           # Configuración del frontend
├── hooks/            # Custom hooks de React
├── lib/              # Utilidades y helpers
├── routes/           # Páginas y routing
├── services/         # Servicios de API
├── styles/           # Estilos globales (Tailwind CSS)
├── types/            # Tipos TypeScript compartidos
├── main.tsx          # Punto de entrada
└── App.tsx           # Componente raíz con routing
```

### Tecnologías Clave

- **React 18** - Biblioteca UI con concurrent features
- **TypeScript** - Tipado estático para mayor robustez
- **Vite** - Bundler rápido con HMR
- **Tailwind CSS v4** - Utility-first CSS framework
- **React Router v6** - Routing del lado del cliente
- **Zustand** - State management ligero
- **Lucide React** - Iconos SVG optimizados

### Convenciones

- Componentes en PascalCase (`Button.tsx`)
- Hooks con prefijo `use` (`useAuth.ts`)
- Tipos en `types/` o colocalizados
- Estilos con Tailwind (evitar CSS custom)
- Tests colocalizados (`Component.test.tsx`)

## Backend (FastAPI + Python)

### Estructura de Directorios

```
backend/app/
├── api/
│   └── v1/           # API versionada
│       ├── router.py # Router principal
│       └── endpoints/# Endpoints por recurso
├── core/             # Configuración central
│   └── config.py     # Pydantic Settings
├── db/               # Capa de base de datos
│   └── session.py    # Engine y SessionLocal
├── models/           # Modelos SQLAlchemy (tablas)
├── repositories/     # Capa de acceso a datos
├── schemas/          # Esquemas Pydantic (request/response)
├── services/         # Lógica de negocio
├── integrations/     # Integraciones externas
└── main.py           # Entry point FastAPI
```

### Flujo de Request

```
Request → Middleware (CORS) → Router (API v1) → Endpoint
    → Dependency Injection (DB Session)
    → Service (Business Logic)
    → Repository (Data Access)
    → Model (SQLAlchemy)
    → Database
Response ← Schema (Pydantic) ← Service ← Repository ← Model
```

### Principios de Diseño

1. **Separación de responsabilidades** - Cada capa tiene un propósito único
2. **Inyección de dependencias** - FastAPI DI para DB, config, auth
3. **Validación temprana** - Pydantic schemas en request/response
4. **Transacciones explícitas** - En services, no en endpoints
5. **Manejo de errores centralizado** - Exception handlers globales

## Base de Datos (PostgreSQL + SQLAlchemy)

### Configuración

- **ORM**: SQLAlchemy 2.0 (API 2.0 style)
- **Migraciones**: Alembic
- **Driver**: psycopg (v3, binary)
- **Pool**: NullPool para tests, QueuePool para producción
- **Health Check**: `pg_isready` en Docker

### Convenciones de Naming

- Tablas: `snake_case`, plural (`users`, `products`)
- Columnas: `snake_case` (`created_at`, `first_name`)
- PK: `id` (UUID o BigInteger)
- FK: `{tabla}_id` (`user_id`, `product_id`)
- Índices: `ix_{tabla}_{columna}`
- Constraints: `ck_{tabla}_{regla}`, `uq_{tabla}_{columna}`

## API Design

### Versionado

Todas las rutas bajo `/api/v1/`

```
GET    /api/v1/health          # Health check básico
GET    /api/v1/status          # Estado detallado
GET    /api/v1/products        # Listar productos
POST   /api/v1/products        # Crear producto
GET    /api/v1/products/{id}   # Obtener producto
PATCH  /api/v1/products/{id}   # Actualizar producto
DELETE /api/v1/products/{id}   # Eliminar producto
```

### Estándares de Respuesta

**Éxito (2xx):**
```json
{
  "data": { ... },
  "meta": { ... }
}
```

**Error (4xx/5xx):**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Descripción legible",
    "details": { ... }
  }
}
```

### Códigos de Estado

- `200` - OK
- `201` - Created
- `204` - No Content
- `400` - Bad Request
- `401` - Unauthorized
- `403` - Forbidden
- `404` - Not Found
- `409` - Conflict
- `422` - Unprocessable Entity (validación)
- `500` - Internal Server Error
- `503` - Service Unavailable

## Seguridad

### Autenticación (Futuro - M9)

- JWT tokens con refresh
- Roles: `admin`, `manager`, `customer`
- Scopes por recurso

### Autorización (Futuro - M8/M9)

- RBAC basado en roles
- Policies por recurso
- Row-level security en DB

### Actual (M1)

- CORS con orígenes explícitos
- Headers de seguridad básicos
- Rate limiting (futuro)
- Logging sin secretos

## Infraestructura

### Desarrollo Local

```
docker-compose.yml
├── db (postgres:16)
│   ├── Puerto: 5432
│   ├── Volume: perfumes_eye_data
│   └── Healthcheck: pg_isready
```

### Variables de Entorno

Ver `.env.example` para lista completa.

### CI/CD Pipeline

GitHub Actions (`.github/workflows/ci.yml`):

1. **Frontend**: Type check → Build → Test
2. **Backend**: Lint (Ruff) → Format check → Test (con Postgres)
3. **Docker**: Validate compose → Build images
4. **Docs**: Verificar archivos requeridos

## Preparación para Escalabilidad

### Inventario Mixto (M4/M6)

La arquitectura soporta desde M1 la distinción:

```python
# En models/ (futuro)
class InventoryType(enum.Enum):
    OWN_STOCK = "own_stock"           # Mercancía propia
    SUPPLIER_STOCK = "supplier_stock" # Mercancía de proveedor
    MADE_TO_ORDER = "made_to_order"   # Bajo pedido
```

### Extensibilidad

- **Módulos independientes** - Fácil extracción a microservicios
- **API versionada** - Cambios sin breaking changes
- **Repository pattern** - Swap de implementación de datos
- **Dependency injection** - Testing y mocking sencillo

## Decisiones Técnicas (ADR)

| ADR | Decisión | Fecha |
|-----|----------|-------|
| 001 | Monolito modular vs Microservicios | 2026-11-29 |
| 002 | PostgreSQL + SQLAlchemy 2 | 2026-11-29 |
| 003 | React + Vite + Tailwind | 2026-11-29 |
| 004 | FastAPI + Pydantic v2 | 2026-11-29 |
| 005 | Docker Compose para desarrollo | 2026-11-29 |
| 006 | GitHub Actions para CI | 2026-11-29 |