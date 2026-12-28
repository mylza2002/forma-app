# API técnica de FORMA

GET /api/v1/health/live/ comprueba que Gunicorn sirve Django. GET /api/v1/health/ready/ exige además SELECT 1, PING al broker, migraciones completas y lectura de la columna id de forma.accounts_user. Ambos devuelven 200 y `{"status":"ok"}` en condiciones normales. Ante dependencia ausente, ready responde 503. El comando health ready comparte [la comprobación](../backend/apps/core/availability.py).

DRF exige IsAuthenticated sin autenticadores hasta F1. Las sondas permiten acceso anónimo. Cada respuesta de /api/ lleva Cache-Control no-store y X-Request-ID generado por el servidor (UUID v4). Fechas ISO 8601. Las listas futuras usarán page desde 1 y page_size por defecto 20, máximo 100, con count, next, previous y results. La idempotencia de series queda para su dominio.

## Errores

[Problem Details RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html) con application/problem+json. Usar code para decisiones del cliente. El [catálogo](../backend/apps/core/api/errors.py) evita transmitir excepciones o valores de entrada. validation_error incluye códigos por campo en fields. Ejemplo de fallo de disponibilidad:

```json
{"type":"urn:forma:problem:service_unavailable","title":"Servicio temporalmente no disponible","status":503,"detail":"Servicio temporalmente no disponible","instance":"urn:uuid:ab47a9ce-c8b4-492c-b5f7-d4ac030fc88c","request_id":"ab47a9ce-c8b4-492c-b5f7-d4ac030fc88c","code":"service_unavailable","message":"Servicio temporalmente no disponible","fields":{}}
```

## Operación

En desarrollo con la base migrada y servicios activos, ejecutar desde la raíz en PowerShell:

```powershell
docker compose run --rm --no-deps -p 127.0.0.1:8100:8100 backend
```

Abrir http://127.0.0.1:8100/api/docs/ y probar ambos GET. Consultar /api/schema/ para el JSON. Detener con Ctrl+C. Estas rutas y los tres recursos Swagger locales solo existen en desarrollo y pruebas. El [esquema público](openapi.json) y los [tipos](../frontend/src/api/schema.d.ts) siguen disponibles en Git.

[Generación, comprobación y evidencias](F0D.md). Para ajustar core.check_database consultar [ADR 0017](adr/0017-sonda.md).
