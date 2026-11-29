# Perfumes EYE

Plataforma de comercio electrónico híbrida para fragancias árabes auténticas y perfumes de diseñador en México.

## 📋 Tabla de Contenidos

- [Arquitectura](#arquitectura)
- [Stack Tecnológico](#stack-tecnológico)
- [Requisitos Previos](#requisitos-previos)
- [Instalación](#instalación)
- [Desarrollo](#desarrollo)
- [Testing](#testing)
- [Documentación](#documentación)
- [Estructura del Proyecto](#estructura-del-proyecto)

## 🏗️ Arquitectura

Perfumes EYE utiliza una arquitectura de **monolito modular** con separación clara entre frontend y backend:

```
┌─────────────────┐     HTTP/REST     ┌─────────────────┐
│   Frontend      │ ◄────────────────► │    Backend      │
│  (React + TS)   │                    │   (FastAPI)     │
└─────────────────┘                    └────────┬────────┘
                                                │
                                                ▼
                                         ┌─────────────────┐
                                         │  PostgreSQL 16  │
                                         └─────────────────┘
```

### Principios Arquitectónicos

1. **Separación frontend/backend** - Comunicación vía API REST
2. **Código tipado y validado** - TypeScript en frontend, Pydantic en backend
3. **Arquitectura modular** - Módulos con responsabilidades claras
4. **Persistencia mediante PostgreSQL** - SQLAlchemy 2 + Alembic
5. **Configuración por variables de entorno** - Pydantic Settings
6. **Desarrollo reproducible** - Docker Compose
7. **Pruebas automatizadas** - Vitest + Pytest
8. **Seguridad desde la primera fase** - CORS, secretos no versionados

## 🛠️ Stack Tecnológico

| Componente | Tecnología |
|------------|------------|
| **Frontend** | React 18 + TypeScript |
| **Bundler** | Vite |
| **UI/Styling** | Tailwind CSS v4 |
| **Routing** | React Router v6 |
| **State Management** | Zustand |
| **Icons** | Lucide React |
| **Backend** | Python 3.12+ + FastAPI |
| **ORM** | SQLAlchemy 2 |
| **Migrations** | Alembic |
| **Database** | PostgreSQL 16 |
| **Validation** | Pydantic v2 |
| **Testing (FE)** | Vitest + Testing Library |
| **Testing (BE)** | Pytest + httpx |
| **Containers** | Docker Compose |
| **CI/CD** | GitHub Actions |

## 📋 Requisitos Previos

- **Node.js** 20 LTS+
- **Python** 3.12+
- **Docker Desktop** con WSL2 (Windows) / Docker Engine (Linux/Mac)
- **Git**
- **PostgreSQL 16** (via Docker)

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone <repository-url>
cd perfumes-eye
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env con tus valores locales
```

### 3. Levantar base de datos

```bash
docker compose up -d
```

### 4. Configurar Backend

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements-dev.txt
```

### 5. Configurar Frontend

```bash
cd frontend
npm install
```

### 6. Ejecutar migraciones

```bash
cd backend
alembic upgrade head
```

## 💻 Desarrollo

### Terminal 1 - Base de datos
```bash
docker compose up -d
```

### Terminal 2 - Backend
```bash
cd backend
.venv\Scripts\Activate.ps1  # Windows
# source .venv/bin/activate  # Linux/Mac
uvicorn app.main:app --reload
```
Backend: http://localhost:8000  
API Docs: http://localhost:8000/api/v1/docs

### Terminal 3 - Frontend
```bash
cd frontend
npm run dev
```
Frontend: http://localhost:5173

## ✅ Testing

### Frontend
```bash
cd frontend
npm run test        # Modo watch
npm run test -- --run  # Una sola ejecución
npm run typecheck   # Verificación de tipos TypeScript
```

### Backend
```bash
cd backend
.venv\Scripts\Activate.ps1
pytest -v
pytest --cov=app    # Con cobertura
```

### Ejecutar todo
```bash
# Desde la raíz del proyecto
docker compose up -d
cd backend && .venv\Scripts\Activate.ps1 && pytest
cd ../frontend && npm run test -- --run && npm run build
```

## 📚 Documentación

| Archivo | Descripción |
|---------|-------------|
| `docs/ARCHITECTURE.md` | Arquitectura general del sistema |
| `docs/DATABASE.md` | Configuración y modelo de base de datos |
| `docs/API.md` | Endpoints y esquemas de la API |
| `docs/SECURITY.md` | Controles y políticas de seguridad |
| `docs/DEVELOPMENT.md` | Guía de entorno de desarrollo |
| `docs/M1_ACCEPTANCE.md` | Criterios de aceptación del M1 |

## 📁 Estructura del Proyecto

```
perfumes-eye/
│
├── frontend/                 # Aplicación React + TypeScript
│   ├── public/
│   ├── src/
│   │   ├── app/             # Configuración de la app
│   │   ├── assets/          # Imágenes, fuentes, etc.
│   │   ├── components/      # Componentes UI reutilizables
│   │   ├── config/          # Configuración del frontend
│   │   ├── hooks/           # Custom hooks
│   │   ├── lib/             # Utilidades y helpers
│   │   ├── routes/          # Páginas y routing
│   │   ├── services/        # Servicios API
│   │   ├── styles/          # Estilos globales (Tailwind)
│   │   ├── types/           # Tipos TypeScript compartidos
│   │   ├── main.tsx         # Entry point
│   │   └── App.tsx          # Componente raíz
│   ├── package.json
│   ├── vite.config.ts
│   └── vitest.config.ts
│
├── backend/                  # API FastAPI + Python
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/         # API versionada
│   │   ├── core/           # Configuración central
│   │   ├── db/             # Base de datos y sesiones
│   │   ├── models/         # Modelos SQLAlchemy
│   │   ├── repositories/   # Capa de acceso a datos
│   │   ├── schemas/        # Esquemas Pydantic
│   │   ├── services/       # Lógica de negocio
│   │   ├── integrations/   # Integraciones externas
│   │   └── main.py         # Entry point FastAPI
│   ├── migrations/         # Migraciones Alembic
│   ├── tests/              # Pruebas unitarias/integración
│   ├── pyproject.toml
│   └── requirements-dev.txt
│
├── infrastructure/           # Configuración de infraestructura
│   ├── docker/
│   └── deployment/
│
├── docs/                     # Documentación técnica
│
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions CI
│
├── .env.example             # Variables de entorno de ejemplo
├── .gitignore
├── docker-compose.yml       # Servicios locales (PostgreSQL)
├── Makefile                 # Comandos de automatización
└── README.md
```

## 🔒 Seguridad

- Las credenciales reales **nunca** se versionan (ver `.gitignore`)
- CORS configurado con orígenes explícitos
- API versionada bajo `/api/v1`
- Configuración mediante Pydantic Settings
- SQL parametrizado vía SQLAlchemy
- Respuestas de error controladas
- Logs sin información sensible

## 📦 Despliegue

El despliegue en producción está fuera del alcance de M1. La infraestructura está preparada para:
- Contenedores Docker
- Variables de entorno para secretos
- Health checks en `/health` y `/api/v1/status`
- PostgreSQL con persistencia de datos

## 🗺️ Roadmap (Hitos Futuros)

- **M2**: Identidad visual y Design System
- **M3**: Storefront y catálogo
- **M4**: Productos, variantes y proveedores
- **M5**: Carrito de compras
- **M6**: Checkout y pagos
- **M7**: WhatsApp Commerce
- **M8**: Administración completa
- **M9**: Seguridad y calidad integral
- **M10**: Lanzamiento nacional

## 📄 Licencia

Proyecto privado - Perfumes EYE. Todos los derechos reservados.