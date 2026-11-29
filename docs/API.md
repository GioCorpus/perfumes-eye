# API Reference

## Base URL

```
Development: http://localhost:8000
Production:  https://api.perfumeseye.mx
```

## Versionado

Todas las rutas están bajo `/api/v1/`

## Endpoints del Sistema (M1)

### Health Check Básico

```
GET /health
```

**Respuesta 200:**
```json
{
  "status": "healthy",
  "application": "Perfumes EYE"
}
```

### Estado Detallado de la API

```
GET /api/v1/status
```

**Respuesta 200:**
```json
{
  "status": "operational",
  "version": "1.0.0",
  "currency": "MXN",
  "market": "MX"
}
```

## Esquemas de Respuesta

### Éxito (2xx)

```json
{
  "data": { ... },
  "meta": { ... }
}
```

### Error (4xx/5xx)

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Descripción legible",
    "details": { ... }
  }
}
```

## Códigos de Estado HTTP

| Código | Significado |
|--------|-------------|
| 200 | OK |
| 201 | Created |
| 204 | No Content |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 422 | Unprocessable Entity |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

## Códigos de Error de Aplicación

| Código | HTTP | Descripción |
|--------|------|-------------|
| VALIDATION_ERROR | 422 | Error de validación de entrada |
| NOT_FOUND | 404 | Recurso no encontrado |
| CONFLICT | 409 | Conflicto de estado (ej. SKU duplicado) |
| UNAUTHORIZED | 401 | Token inválido o expirado |
| FORBIDDEN | 403 | Sin permisos para la acción |
| INTERNAL_ERROR | 500 | Error interno del servidor |
| SERVICE_UNAVAILABLE | 503 | Dependencia externa no disponible |

## Autenticación (Futuro - M9)

```
Authorization: Bearer <jwt_token>
```

### Roles Planificados

- `admin` - Acceso total
- `manager` - Gestión de catálogo, órdenes, inventario
- `customer` - Perfil propio, órdenes, carrito

## Rate Limiting (Futuro - M9)

- `X-RateLimit-Limit`: Límite de requests
- `X-RateLimit-Remaining`: Requests restantes
- `X-RateLimit-Reset`: Timestamp de reset

## Paginación (Futuro - M3/M4)

### Request

```
GET /api/v1/products?page=1&per_page=20
```

### Response

```json
{
  "data": [...],
  "meta": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "total_pages": 8
  }
}
```

## Filtros Comunes (Futuro)

```
GET /api/v1/products?status=active&category=perfumes&min_price=100&max_price=500
```

## Documentación Interactiva

- Swagger UI: `http://localhost:8000/api/v1/docs`
- ReDoc: `http://localhost:8000/api/v1/redoc`
- OpenAPI JSON: `http://localhost:8000/api/v1/openapi.json`

## Versionado de API

| Versión | Estado | Fecha |
|---------|--------|-------|
| v1 | Actual | 2026-11-29 |

## Changelog

### v1.0.0 (2026-11-29)
- Health check endpoints
- Configuración base de API
- CORS y middleware de seguridad