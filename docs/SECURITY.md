# Políticas de Seguridad

## Principios Generales

1. **Defense in Depth** - Múltiples capas de seguridad
2. **Least Privilege** - Permisos mínimos necesarios
3. **Secure by Default** - Configuración segura out-of-the-box
4. **No Secrets in Code** - Nunca versionar credenciales
5. **Audit Trail** - Logs de eventos de seguridad

## Gestión de Secretos

### Desarrollo Local

```bash
# .env (NO versionado - ver .gitignore)
cp .env.example .env
# Editar con valores locales
```

### Producción

- Usar secret manager del proveedor (AWS Secrets Manager, Azure Key Vault, GCP Secret Manager)
- Inyectar como variables de entorno en runtime
- Rotar credenciales periódicamente

### Variables Sensibles

| Variable | Descripción | Rotación |
|----------|-------------|----------|
| `POSTGRES_PASSWORD` | Password de base de datos | 90 días |
| `JWT_SECRET_KEY` | Firma de tokens JWT | 180 días |
| `ENCRYPTION_KEY` | Cifrado de datos sensibles | Anual |
| `EXTERNAL_API_KEYS` | Keys de proveedores | Según proveedor |

## CORS Configuration

```python
# backend/app/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Lista explícita
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
)
```

**Regla**: Nunca usar `allow_origins=["*"]` en producción.

## Headers de Seguridad

### Implementados (M1)

```python
# middleware de seguridad (futuro)
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response
```

### CSP (Futuro - M2/M9)

```
Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:;
```

## Validación de Entrada

### Pydantic Schemas

- Validación automática en request/response
- Tipado estricto
- Sanitización de strings
- Límites de longitud

```python
# Ejemplo
class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    price: Decimal = Field(..., gt=0, decimal_places=2)
    sku: str = Field(..., pattern=r'^[A-Z0-9-]+$')
```

### SQL Injection Prevention

- **Solo SQLAlchemy ORM** - Nunca raw SQL con interpolación
- Parámetros vinculados automáticamente
- `text()` solo con `:params` nombrados

```python
# ✅ Seguro
session.execute(text("SELECT * FROM users WHERE email = :email"), {"email": email})

# ❌ Inseguro - NUNCA HACER
session.execute(f"SELECT * FROM users WHERE email = '{email}'")
```

## Autenticación y Autorización (Futuro - M9)

### JWT Tokens

- Access token: 15 min
- Refresh token: 7 días (rotativo)
- Claims: `sub`, `role`, `permissions`, `exp`, `iat`

### Password Hashing

- Argon2id (recomendado) o bcrypt
- Cost factor ≥ 12
- Salt único por password

### MFA (Futuro)

- TOTP (Google Authenticator, Authy)
- Backup codes
- Obligatorio para roles admin/manager

## Logging de Seguridad

### Eventos a Loggear

- Login exitoso/fallido
- Cambios de contraseña
- Escalación de privilegios
- Acceso a datos sensibles
- Errores de validación masivos (posible ataque)

### Formato de Log

```json
{
  "timestamp": "2026-11-29T10:30:00Z",
  "level": "WARNING",
  "event": "LOGIN_FAILED",
  "user_id": null,
  "ip": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "details": { "reason": "invalid_password" }
}
```

### No Loggear

- Passwords
- Tokens completos
- Números de tarjeta
- PII innecesario

## Protección de Datos

### En Tránsito

- TLS 1.2+ obligatorio
- HSTS en producción
- Certificate pinning (apps móviles)

### En Reposo

- PostgreSQL: Transparent Data Encryption (TDE)
- Backups cifrados
- Volúmenes Docker cifrados (producción)

### PII (Datos Personales)

- Minimizar recolección
- Cifrar campos sensibles (email, teléfono, dirección)
- Derecho al olvido (GDPR/LFPDPPP México)

## Dependencias

### Escaneo de Vulnerabilidades

```bash
# Frontend
npm audit

# Backend
pip-audit
# o
safety check
```

### Actualizaciones

- Revisar dependencias semanalmente
- Actualizar patches de seguridad en 48h
- Actualizaciones menores/mayores en sprint planificado

## Incident Response

### Clasificación de Severidad

| Nivel | Descripción | SLA Respuesta |
|-------|-------------|---------------|
| P0 - Crítico | Brecha activa, datos expuestos | 1 hora |
| P1 - Alto | Vulnerabilidad exploitable | 4 horas |
| P2 - Medio | Configuración insegura | 24 horas |
| P3 - Bajo | Mejora de hardening | Próximo sprint |

### Procedimiento Básico

1. **Detectar** - Alertas, logs, reportes
2. **Contener** - Aislar sistema, revocar tokens
3. **Erradicar** - Parchear, rotar secretos
4. **Recuperar** - Restaurar servicio, verificar
5. **Post-mortem** - Documentar, mejorar

## Compliance México

### LFPDPPP (Ley Federal de Protección de Datos Personales)

- Aviso de privacidad visible
- Consentimiento explícito para datos sensibles
- Derechos ARCO (Acceso, Rectificación, Cancelación, Oposición)
- Oficial de privacidad designado

### NOM-151-SCFI (Conservación de Mensajes de Datos)

- Timestamps certificados
- Integridad de logs de auditoría
- Retención mínima 5 años

## Checklist de Seguridad por Release

- [ ] No hay secretos en código/git
- [ ] CORS configurado restrictivamente
- [ ] Headers de seguridad presentes
- [ ] Validación Pydantic en todos los endpoints
- [ ] SQLAlchemy ORM usado consistentemente
- [ ] Logs sin información sensible
- [ ] Dependencias escaneadas (npm audit, pip-audit)
- [ ] Tests de seguridad pasan
- [ ] Documentación actualizada