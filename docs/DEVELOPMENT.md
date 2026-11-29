# Entorno de Desarrollo

## Requisitos Previos

### Software Requerido

| Herramienta | Versión | Propósito |
|-------------|---------|-----------|
| Git | 2.40+ | Control de versiones |
| Node.js | 20 LTS | Runtime frontend |
| npm | 10+ | Gestor paquetes frontend |
| Python | 3.12+ | Runtime backend |
| Docker Desktop | 4.25+ | Contenedores (PostgreSQL) |
| VS Code | Latest | IDE recomendado |

### Extensiones VS Code Recomendadas

- ESLint
- Prettier
- Tailwind CSS IntelliSense
- Python
- Pylint
- Ruff
- Docker
- REST Client
- Auto Rename Tag
- Code Spell Checker

## Configuración Inicial

### 1. Clonar y Configurar

```bash
git clone <repository-url>
cd perfumes-eye
cp .env.example .env
```

### 2. Base de Datos

```bash
docker compose up -d
docker compose ps
docker compose logs db
```

### 3. Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1  # Windows
# source .venv/bin/activate  # Linux/Mac
pip install --upgrade pip
pip install -r requirements-dev.txt
alembic upgrade head
```

### 4. Frontend

```bash
cd frontend
npm install
```

## Ejecución Diaria

### Tres Terminales

```bash
# Terminal 1 - Base de datos
docker compose up -d

# Terminal 2 - Backend
cd backend
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000

# Terminal 3 - Frontend
cd frontend
npm run dev
```

### URLs de Desarrollo

| Servicio | URL |
|----------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/api/v1/docs |
| ReDoc | http://localhost:8000/api/v1/redoc |
| Health Check | http://localhost:8000/health |

## Comandos Útiles

### Backend

```bash
# Tests
pytest -v
pytest --cov=app --cov-report=html

# Linting
ruff check .
ruff format .
ruff check --fix .

# Migraciones
alembic revision --autogenerate -m "descripción"
alembic upgrade head
alembic downgrade -1
alembic history
```

### Frontend

```bash
# Desarrollo
npm run dev

# Build
npm run build
npm run preview

# Tests
npm run test
npm run test -- --run
npm run test -- --coverage

# Type checking
npm run typecheck
```

### Docker

```bash
docker compose up -d
docker compose logs -f db
docker compose down
docker compose down -v  # CUIDADO: borra datos
docker compose build --no-cache
docker compose ps
```

## Estructura de Commits

### Convención (Conventional Commits)

```
<tipo>(<alcance>): <descripción>
```

### Tipos

| Tipo | Descripción |
|------|-------------|
| `feat` | Nueva funcionalidad |
| `fix` | Corrección de bug |
| `docs` | Documentación |
| `style` | Formato |
| `refactor` | Refactorización |
| `test` | Tests |
| `chore` | Mantenimiento |
| `perf` | Rendimiento |

### Ejemplos

```
feat(auth): add JWT token refresh endpoint
fix(cart): correct quantity calculation
docs(api): update endpoint documentation
refactor(db): extract base model mixins
test(products): add variant creation tests
chore(deps): update fastapi to 0.110
```

## Flujo de Trabajo Git

### Ramas

- `main` - Producción
- `develop` - Integración (opcional)
- `feat/*` - Features
- `fix/*` - Bugfixes

### Pull Request Checklist

- [ ] Tests pasan localmente
- [ ] CI pasa en GitHub
- [ ] TypeScript compila sin errores
- [ ] Ruff lint/format pasa
- [ ] Documentación actualizada
- [ ] No hay secretos en diff

## Debugging

### Backend - VS Code

```json
// .vscode/launch.json
{
  "configurations": [
    {
      "name": "FastAPI Debug",
      "type": "debugpy",
      "request": "launch",
      "module": "uvicorn",
      "args": ["app.main:app", "--reload", "--port", "8000"],
      "cwd": "${workspaceFolder}/backend",
      "envFile": "${workspaceFolder}/backend/.env"
    }
  ]
}
```

### Frontend - VS Code

```json
// .vscode/launch.json
{
  "configurations": [
    {
      "name": "Launch Chrome",
      "type": "chrome",
      "request": "launch",
      "url": "http://localhost:5173",
      "webRoot": "${workspaceFolder}/frontend/src"
    }
  ]
}
```

### React DevTools

- Instalar extensión de navegador
- Inspeccionar componentes, props, state
- Profiler para rendimiento

## Base de Datos - Herramientas

### CLI

```bash
docker exec -it perfumes-eye-db psql -U perfumes_eye -d perfumes_eye
\dt              # Listar tablas
\d+ tabla        # Detalle tabla
\l               # Listar BDs
\du              # Listar usuarios
```

### GUI Recomendadas

- **DBeaver** - Gratis, multiplataforma
- **pgAdmin** - Web-based
- **TablePlus** - Mac/Windows
- **DataGrip** - JetBrains

## Variables de Entorno

### Archivos

| Archivo | Propósito | Versionado |
|---------|-----------|------------|
| `.env.example` | Template | ✅ Sí |
| `.env` | Desarrollo local | ❌ No |
| `.env.local` | Overrides locales | ❌ No |

Ver `.env.example` para lista completa.

## Troubleshooting Común

### Puerto 5173 ocupado
```bash
netstat -ano | findstr :5173
taskkill /PID <PID> /F
```

### Puerto 8000 ocupado
```bash
uvicorn app.main:app --reload --port 8001
```

### Base de datos no conecta
```bash
docker compose ps
docker compose logs db
docker compose restart db
docker inspect perfumes-eye-db | grep Health -A 10
```

### Migraciones fallan
```bash
alembic current
alembic upgrade head --sql
alembic downgrade base
alembic upgrade head
```

### Dependencias rotas
```bash
# Frontend
rm -rf node_modules package-lock.json
npm install

# Backend
rm -rf .venv
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

## Makefile

```makefile
# Makefile (raíz del proyecto)
.PHONY: help dev test lint build clean

help:
	@echo "Comandos:"
	@echo "  make dev      - Entorno desarrollo"
	@echo "  make test     - Tests"
	@echo "  make lint     - Linting"
	@echo "  make build    - Build"
	@echo "  make clean    - Limpiar"

dev:
	docker compose up -d
	cd backend && .venv\Scripts\Activate.ps1 && uvicorn app.main:app --reload &
	cd frontend && npm run dev

test:
	cd backend && .venv\Scripts\Activate.ps1 && pytest -v
	cd frontend && npm run test -- --run

lint:
	cd backend && .venv\Scripts\Activate.ps1 && ruff check . && ruff format --check .
	cd frontend && npm run typecheck

build:
	cd frontend && npm run build
	cd backend && .venv\Scripts\Activate.ps1 && pip install -e .

clean:
	docker compose down -v
	rm -rf frontend/node_modules frontend/dist
	rm -rf backend/.venv backend/__pycache__ backend/.pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
```