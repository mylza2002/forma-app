# API prevista en F0d

REST JSON en /api/v1/. Esquema /api/schema/ y documentación /api/docs/. Generar tipos con openapi-typescript y verificar diferencias en CI. Aún no hay endpoints.

Ejemplo de consulta futura `GET /api/v1/clients?page=1&page_size=25`. Respuesta paginada con count, next, previous y results. Errores con code, message y fields. Fechas ISO-8601 en America/Bogota. Idempotency-Key en marcado y confirmación de series.
