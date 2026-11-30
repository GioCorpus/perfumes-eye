---
name: perfumes-eye-architect
description: Enforces modular monolith boundaries, MXN currency handling, and mixed-inventory rules for Perfumes EYE
---

# Perfumes EYE Architect Skill

## When to Use
- Starting any new feature in the Perfumes EYE codebase
- Reviewing PRs for architectural compliance
- Designing new modules, services, or database schemas
- Any cross-cutting concern affecting both frontend and backend

## When NOT to Use
- Pure frontend UI component work (use `perfumes-eye-frontend-luxury`)
- Pure backend endpoint implementation (use `perfumes-eye-backend-fastapi`)
- Milestone verification tasks (use `perfumes-eye-milestone-gatekeeper`)

## Non-Negotiable Rules

### 1. Modular Monolith Boundaries
- **No business logic in React UI components** — all domain rules live in `backend/app/services/`
- **No raw SQL or business rules in FastAPI route handlers** — endpoints are thin adapters calling `services/`
- **Data access only through repositories** — `services/` depend on `repositories/`, never directly on `models/`
- **Frontend `services/` = HTTP clients only** — no business logic, no state mutations

### 2. MXN Currency Handling (Strict)
- **Backend**: All monetary values stored as **integer cents** (`int` / `Numeric(12, 2)` in DB) — field names end in `_mxn` (e.g., `price_mxn`, `unit_price_snapshot_mxn`, `subtotal_mxn`)
- **Frontend**: Display via `Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN' })` — utility in `frontend/src/lib/currency.ts`
- **Never** use `float`/`Decimal` for storage; never format currency in components directly

### 3. Mixed-Inventory Rules
| Inventory Source | Stock Enforcement | Lead Time | Use Case |
|------------------|-------------------|-----------|----------|
| `OWN_STOCK` | Hard cap: `available_quantity = stock_on_hand - reserved_quantity` | 0 days | Owned warehouse stock |
| `SUPPLIER_STOCK` | No cap (unlimited qty), but validates `is_active` | `lead_time_days` (e.g., 7) | Supplier dropship |
| `MADE_TO_ORDER` | No cap, validates `is_active` | `lead_time_days` (e.g., 14) | Custom/batch production |

- **Never** conflate `SUPPLIER_STOCK` with `OWN_STOCK` — they have different availability semantics
- Cart validation (`CartService.validate_cart`) returns `immediate_items_count` (OWN_STOCK) vs `backorder_items_count` (SUPPLIER_STOCK + MADE_TO_ORDER)
- Price snapshots captured at `CartItem.unit_price_snapshot_mxn` at add time

### 4. Spanish Language & Mexico Market
- All user-facing strings in **Spanish**
- Timezone: `America/Mexico_City` (ISO strings in UTC)
- API error messages in Spanish with structured detail: `{ "message": "...", "variant_id": 123, "sku": "ABC" }`

## Step-by-Step Workflow

### Adding a New Domain Module (Backend)
1. **Model** → `backend/app/models/<module>.py` (SQLAlchemy 2, Mapped types)
2. **Migration** → `alembic revision --autogenerate -m "<description>"` in `backend/`
3. **Schema** → `backend/app/schemas/<module>.py` (Pydantic v2, request/response separation)
4. **Repository** → `backend/app/repositories/<module>.py` (data access only, no business logic)
5. **Service** → `backend/app/services/<module>.py` (business logic, transactions, validation)
6. **Endpoint** → `backend/app/api/v1/endpoints/<module>.py` (thin, DI `get_<module>_service`)
7. **Router registration** → `backend/app/api/v1/router.py`
8. **Tests** → `backend/tests/test_<module>.py` (HTTPX ASGITransport, pytest-asyncio)

### Adding a New Feature (Frontend)
1. **Types** → `frontend/src/types/<feature>.ts` (shared interfaces)
2. **API Client** → `frontend/src/services/<feature>.ts` (fetch wrappers, no logic)
3. **Store** → `frontend/src/store/<feature>.ts` (Zustand, pure state + actions)
4. **Components** → `frontend/src/components/<feature>/` (UI only, consume store)
5. **Page/Route** → `frontend/src/routes/<FeaturePage>.tsx` (compose components)
6. **Register route** → `frontend/src/App.tsx`
7. **Tests** → `frontend/src/routes/<FeaturePage>.test.tsx` (Vitest + Testing Library)

## Verification Checklist

Run these exact commands from the project root:

```bash
# Backend
cd backend
.venv\Scripts\Activate.ps1
ruff check .
ruff format --check .
pytest -v
alembic upgrade head
alembic current

# Frontend
cd frontend
npm run typecheck
npm run build
npm run test -- --run

# Full CI simulation
cd ..
docker compose config  # validates docker-compose.yml
```

All commands must pass with **zero errors** before considering any change complete.