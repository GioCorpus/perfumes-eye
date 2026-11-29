# M1 Acceptance Criteria - Verification Report

## Resumen Ejecutivo

Este documento registra la verificación de todos los criterios de aceptación para el Milestone 1 (Foundation) de Perfumes EYE.

**Fecha de Verificación**: 2026-11-29
**Versión**: 1.0.0
**Estado General**: PENDING_VERIFICATION

---

## Checklist de Verificación M1

### M1-01: Repositorio Git Creado y Organizado
- [ ] `git init` ejecutado
- [ ] Estructura de directorios creada
- [ ] `.gitignore` configurado correctamente
- [ ] Primer commit realizado

**Evidencia**: 
```
$ git log --oneline -1
<commit-hash> Initial commit - M1 Foundation structure
```

### M1-02: Frontend React + TypeScript Compilando
- [ ] `npm create vite@latest frontend -- --template react-ts` ejecutado
- [ ] Dependencias instaladas (`npm install`)
- [ ] `npm run build` completa sin errores
- [ ] `npm run typecheck` pasa sin errores
- [ ] Tailwind CSS v4 configurado y funcional

**Evidencia**:
```
$ cd frontend && npm run build
> vite build
✓ built in XXXms
```

### M1-03: Backend FastAPI Ejecutándose
- [ ] Python 3.12+ virtual environment creado
- [ ] Dependencias instaladas (`pip install -r requirements-dev.txt`)
- [ ] `uvicorn app.main:app --reload` inicia correctamente
- [ ] Endpoint `/health` responde 200
- [ ] Endpoint `/api/v1/status` responde 200

**Evidencia**:
```
$ curl http://localhost:8000/health
{"status":"healthy","application":"Perfumes EYE"}

$ curl http://localhost:8000/api/v1/status
{"status":"operational","version":"1.0.0","currency":"MXN","market":"MX"}
```

### M1-04: PostgreSQL Operativo en Docker
- [ ] `docker compose up -d` levanta contenedor
- [ ] Health check `pg_isready` pasa
- [ ] Puerto 5432 accesible
- [ ] Base de datos `perfumes_eye` creada
- [ ] Usuario `perfumes_eye` con permisos

**Evidencia**:
```
$ docker compose ps
NAME                STATUS              PORTS
perfumes-eye-db     Up (healthy)        0.0.0.0:5432->5432/tcp

$ docker exec perfumes-eye-db pg_isready -U perfumes_eye -d perfumes_eye
/var/run/postgresql:5432 - accepting connections
```

### M1-05: Persistencia de Datos Comprobada
- [ ] Volumen `perfumes_eye_data` creado
- [ ] Datos persisten tras `docker compose down && docker compose up -d`
- [ ] Verificación de tabla `alembic_version` tras migraciones

**Evidencia**:
```
$ docker compose down && docker compose up -d
$ docker exec perfumes-eye-db psql -U perfumes_eye -d perfumes_eye -c "SELECT * FROM alembic_version;"
 version_num
-------------
 <revision-id>
```

### M1-06: Variables de Entorno Protegidas
- [ ] `.env.example` existe con valores placeholder
- [ ] `.env` en `.gitignore`
- [ ] No hay secretos hardcodeados en código
- [ ] `POSTGRES_PASSWORD=CHANGE_ME_LOCAL` en example
- [ ] Pydantic Settings carga configuración correctamente

**Evidencia**:
```
$ cat .gitignore | grep -E "^\.env"
.env
.env.local
.env.*.local

$ grep -r "CHANGE_ME_LOCAL" --include="*.py" --include="*.ts" .
# Solo debe aparecer en .env.example
```

### M1-07: API Health y Status Respondiendo
- [ ] `GET /health` → 200 + JSON válido
- [ ] `GET /api/v1/status` → 200 + JSON válido
- [ ] CORS configurado para `http://localhost:5173`
- [ ] Response time < 100ms local

**Evidencia**:
```
$ curl -i http://localhost:8000/health
HTTP/1.1 200 OK
content-type: application/json
{"status":"healthy","application":"Perfumes EYE"}

$ curl -i http://localhost:8000/api/v1/status
HTTP/1.1 200 OK
content-type: application/json
{"status":"operational","version":"1.0.0","currency":"MXN","market":"MX"}
```

### M1-08: SQLAlchemy y Alembic Configurados
- [ ] `alembic init migrations` ejecutado
- [ ] `alembic.ini` configurado con `sqlalchemy.url` dinámico
- [ ] `migrations/env.py` importa `Base` y `settings`
- [ ] `alembic revision --autogenerate -m "initial"` genera migración
- [ ] `alembic upgrade head` aplica sin errores
- [ ] Modelo `Base` declarativo funcional

**Evidencia**:
```
$ cd backend && alembic upgrade head
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> <rev>, initial
```

### M1-09: Pruebas Automatizadas Aprobadas

#### Frontend (Vitest)
- [ ] `npm run test -- --run` pasa
- [ ] Test `HomePage` renderiza correctamente
- [ ] Cobertura básica > 50%

#### Backend (Pytest)
- [ ] `pytest -v` pasa
- [ ] Test `test_health_endpoint` pasa
- [ ] Test `test_status_endpoint` pasa
- [ ] Test con base de datos real (PostgreSQL test)

**Evidencia**:
```
$ cd frontend && npm run test -- --run
 PASS  src/routes/HomePage.test.tsx
 ✓ renders the main heading
 ✓ renders feature cards

$ cd backend && pytest -v
tests/test_health.py::test_health_endpoint PASSED
tests/test_health.py::test_status_endpoint PASSED
```

### M1-10: GitHub Actions CI Ejecutando
- [ ] Workflow `.github/workflows/ci.yml` creado
- [ ] Jobs: frontend, backend, docker, docs
- [ ] Push a main/develop ejecuta CI
- [ ] Todos los jobs pasan en verde
- [ ] Artefactos de cobertura subidos (opcional)

**Evidencia**:
- Link a GitHub Actions run: `https://github.com/<org>/perfumes-eye/actions/runs/<run-id>`
- Status badge: ![CI](https://github.com/<org>/perfumes-eye/workflows/CI/badge.svg)

### M1-11: Documentación Técnica Creada
- [ ] `README.md` - Instalación y ejecución
- [ ] `docs/ARCHITECTURE.md` - Arquitectura general
- [ ] `docs/DATABASE.md` - Configuración persistencia
- [ ] `docs/API.md` - Endpoints iniciales
- [ ] `docs/SECURITY.md` - Controles seguridad
- [ ] `docs/DEVELOPMENT.md` - Entorno desarrollo
- [ ] `docs/M1_ACCEPTANCE.md` - Este archivo

**Verificación**:
```
$ ls docs/
ARCHITECTURE.md  API.md  DATABASE.md  DEVELOPMENT.md  M1_ACCEPTANCE.md  SECURITY.md
```

### M1-12: Auditoría Final Sin Errores Críticos
- [ ] No hay secretos en repositorio (`git-secrets` o `trufflehog`)
- [ ] No hay vulnerabilidades críticas en dependencias (`npm audit`, `pip-audit`)
- [ ] Build limpio en CI
- [ ] Tests pasan en CI
- [ ] Documentación completa y accesible
- [ ] README permite reproducir entorno en < 15 min

**Evidencia**:
```
$ trufflehog filesystem . --no-verification
# Sin hallazgos

$ npm audit --audit-level=high
# 0 vulnerabilities

$ pip-audit
# No known vulnerabilities found
```

---

## Matriz de Trazabilidad

| Requisito M1 | Tarea | Verificación | Estado |
|--------------|-------|--------------|--------|
| Repositorio | M1-01 | Git log, estructura | ☐ |
| Frontend | M1-02 | Build, typecheck | ☐ |
| Backend | M1-03 | Health endpoints | ☐ |
| PostgreSQL | M1-04 | Docker ps, pg_isready | ☐ |
| Persistencia | M1-05 | Volume survival | ☐ |
| Secrets | M1-06 | Gitignore, scan | ☐ |
| API | M1-07 | Curl endpoints | ☐ |
| ORM/Migrations | M1-08 | Alembic upgrade | ☐ |
| Tests | M1-09 | Vitest + Pytest | ☐ |
| CI/CD | M1-10 | GitHub Actions | ☐ |
| Docs | M1-11 | File existence | ☐ |
| Audit | M1-12 | Security scan | ☐ |

---

## Resultado Final

### M1 PASS/FAIL

**Criterios para PASS:**
- ✅ Todos los 12 criterios P0 verificados con evidencia
- ✅ CI pipeline pasa completamente
- ✅ PostgreSQL persiste datos tras reinicio
- ✅ Cero secretos expuestos
- ✅ Documentación permite reproducción

**Decisión**: 
- [ ] **PASS** - M1 completado, listo para M2
- [ ] **FAIL** - Requiere correcciones (detallar abajo)

---

## Issues Encontrados

| ID | Severidad | Descripción | Acción Correctiva | Estado |
|----|-----------|-------------|-------------------|--------|
| | | | | |

---

## Próximos Pasos (M2)

Al aprobar M1, iniciar M2: Identidad Visual y Design System
- Tokens de diseño (colores, tipografía, espaciado)
- Componentes base (Button, Input, Card, Modal)
- Storybook configurado
- Theme provider (light/dark)
- Icon system

---

**Firma de Verificación**

```
Verificado por: _________________________
Fecha: _________________________
Rol: _________________________
```