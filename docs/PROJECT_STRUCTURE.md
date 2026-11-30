# Estructura del Proyecto — Perfumes EYE

```text
perfumes-eye/
├── .github/
│   └── workflows/
│       └── ci.yml          # Pipeline de integración continua (lint, build y tests)
├── backend/
│   ├── app/
│   │   ├── api/            # Routers y endpoints de la API (incluyendo /api/v1)
│   │   ├── core/           # Configuración (pydantic-settings), sesión DB y utilidades base
│   │   ├── db/             # Conexión, ciclos de sesión y scripts de soporte
│   │   ├── integrations/   # Adaptadores externos (pagos, envíos, WhatsApp, storage)
│   │   ├── models/         # Modelos ORM con SQLAlchemy 2
│   │   ├── repositories/   # Acceso a datos y consultas encapsuladas
│   │   ├── schemas/        # Contratos de entrada/salida con Pydantic
│   │   ├── services/       # Reglas de negocio y casos de uso
│   │   └── main.py         # Instancia de FastAPI, CORS y /health
│   ├── migrations/         # Migraciones de base de datos con Alembic
│   ├── tests/              # Pruebas automatizadas con Pytest y HTTPX
│   └── pyproject.toml      # Dependencias y configuración de herramientas (Ruff, Pytest)
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT.md
│   ├── PROJECT_STRUCTURE.md
│   ├── DATABASE.md
│   ├── API.md
│   ├── SECURITY.md
│   ├── DESIGN_SYSTEM.md
│   ├── M1_ACCEPTANCE.md
│   ├── M1_FINAL_REPORT.md
│   ├── M2_ACCEPTANCE.md
│   └── M2_FINAL_REPORT.md
├── frontend/
│   ├── public/             # Archivos estáticos públicos
│   ├── src/
│   │   ├── app/            # Inicialización y proveedores de aplicación
│   │   ├── assets/         # Recursos gráficos y multimedia
│   │   ├── components/     # Componentes reutilizables de UI y layout
│   │   ├── config/         # Constantes y configuración del cliente
│   │   ├── hooks/          # Hooks personalizados
│   │   ├── lib/            # Utilidades y formateadores (ej. moneda MXN)
│   │   ├── routes/         # Definición de rutas de la aplicación
│   │   ├── services/       # Cliente HTTP y comunicación con el backend
│   │   ├── styles/         # Tokens de diseño, fuentes y estilos globales
│   │   ├── types/          # Tipos e interfaces TypeScript
│   │   └── main.tsx        # Punto de entrada de React
│   ├── package.json
│   └── vite.config.ts
├── infrastructure/         # Archivos auxiliares de contenedores o despliegue
├── .env.example            # Plantilla de variables de entorno (sin secretos)
├── .gitignore              # Exclusiones de Git (.env, .venv, node_modules, etc.)
├── docker-compose.yml      # Servicios locales (PostgreSQL 16)
└── README.md               # Punto de entrada principal con tabla de contenidos
```