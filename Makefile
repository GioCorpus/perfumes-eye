# Perfumes EYE - Makefile
# Comandos de automatización para desarrollo

.PHONY: help dev test lint build clean db-up db-down db-logs backend-install frontend-install

# Variables
FRONTEND_DIR := frontend
BACKEND_DIR := backend
VENV_ACTIVATE := $(BACKEND_DIR)/.venv/Scripts/Activate.ps1

help: ## Mostrar esta ayuda
	@echo "Perfumes EYE - Comandos disponibles:"
	@echo ""
	@echo "Desarrollo:"
	@echo "  make dev           - Levantar entorno completo (3 terminales)"
	@echo "  make dev-backend   - Solo backend"
	@echo "  make dev-frontend  - Solo frontend"
	@echo "  make db-up         - Levantar PostgreSQL"
	@echo "  make db-down       - Bajar PostgreSQL"
	@echo "  make db-logs       - Ver logs de PostgreSQL"
	@echo ""
	@echo "Testing:"
	@echo "  make test          - Ejecutar todos los tests"
	@echo "  make test-backend  - Tests backend"
	@echo "  make test-frontend - Tests frontend"
	@echo ""
	@echo "Calidad:"
	@echo "  make lint          - Linting backend + frontend"
	@echo "  make format        - Formatear código"
	@echo ""
	@echo "Build:"
	@echo "  make build         - Build frontend + backend"
	@echo "  make build-frontend - Build frontend"
	@echo ""
	@echo "Mantenimiento:"
	@echo "  make clean         - Limpiar artefactos"
	@echo "  make backend-install  - Instalar deps backend"
	@echo "  make frontend-install - Instalar deps frontend"

dev: ## Levantar entorno de desarrollo completo
	@echo "Iniciando PostgreSQL..."
	docker compose up -d
	@echo "Iniciando Backend (terminal separada recomendada)..."
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && uvicorn app.main:app --reload &
	@echo "Iniciando Frontend (terminal separada recomendada)..."
	cd $(FRONTEND_DIR) && npm run dev

dev-backend: ## Solo backend
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && uvicorn app.main:app --reload

dev-frontend: ## Solo frontend
	cd $(FRONTEND_DIR) && npm run dev

db-up: ## Levantar PostgreSQL
	docker compose up -d

db-down: ## Bajar PostgreSQL
	docker compose down

db-down-volumes: ## Bajar PostgreSQL y borrar volúmenes (CUIDADO)
	docker compose down -v

db-logs: ## Ver logs de PostgreSQL
	docker compose logs -f db

db-shell: ## Conectar a PostgreSQL CLI
	docker exec -it perfumes-eye-db psql -U perfumes_eye -d perfumes_eye

backend-install: ## Instalar dependencias backend
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pip install -r requirements-dev.txt

frontend-install: ## Instalar dependencias frontend
	cd $(FRONTEND_DIR) && npm install

test: ## Ejecutar todos los tests
	@echo "=== Backend Tests ==="
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pytest -v
	@echo "=== Frontend Tests ==="
	cd $(FRONTEND_DIR) && npm run test -- --run

test-backend: ## Tests backend
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pytest -v

test-frontend: ## Tests frontend
	cd $(FRONTEND_DIR) && npm run test -- --run

test-backend-cov: ## Tests backend con cobertura
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pytest --cov=app --cov-report=html --cov-report=term

test-frontend-cov: ## Tests frontend con cobertura
	cd $(FRONTEND_DIR) && npm run test -- --run --coverage

lint: ## Linting completo
	@echo "=== Backend Lint (Ruff) ==="
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && ruff check . && ruff format --check .
	@echo "=== Frontend Type Check ==="
	cd $(FRONTEND_DIR) && npm run typecheck

format: ## Formatear código
	@echo "=== Backend Format (Ruff) ==="
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && ruff format . && ruff check --fix .
	@echo "=== Frontend (Prettier si configurado) ==="
	cd $(FRONTEND_DIR) && npx prettier --write . 2>/dev/null || echo "Prettier no configurado"

build: ## Build completo
	@echo "=== Frontend Build ==="
	cd $(FRONTEND_DIR) && npm run build
	@echo "=== Backend Install (editable) ==="
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pip install -e .

build-frontend: ## Build frontend
	cd $(FRONTEND_DIR) && npm run build

build-backend: ## Build backend (install editable)
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pip install -e .

clean: ## Limpiar artefactos
	docker compose down -v
	rm -rf $(FRONTEND_DIR)/node_modules $(FRONTEND_DIR)/dist
	rm -rf $(BACKEND_DIR)/.venv $(BACKEND_DIR)/__pycache__ $(BACKEND_DIR)/.pytest_cache $(BACKEND_DIR)/.ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true

migrate: ## Ejecutar migraciones
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && alembic upgrade head

migrate-create: ## Crear migración (uso: make migrate-create MSG="descripción")
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && alembic revision --autogenerate -m "$(MSG)"

migrate-downgrade: ## Revertir última migración
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && alembic downgrade -1

migrate-history: ## Ver historial migraciones
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && alembic history

security-scan: ## Escaneo de seguridad
	@echo "=== Frontend Audit ==="
	cd $(FRONTEND_DIR) && npm audit --audit-level=high
	@echo "=== Backend Audit ==="
	cd $(BACKEND_DIR) && $(VENV_ACTIVATE) && pip-audit

docker-build: ## Build imágenes Docker
	docker compose build

docker-build-nocache: ## Build imágenes Docker sin cache
	docker compose build --no-cache

# Default target
.DEFAULT_GOAL := help