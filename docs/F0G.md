# F0g · Integración continua y cierre técnico

Requisitos registrados antes de implementar. Todos obligatorios y pendientes hasta verificar. Sin cambios en finanzas, F1, negocio, HSTS definitivo ni merge. Mantener PR #1 en borrador. El cierre formal y el merge requieren decisiones posteriores independientes.

|ID|Condición y evidencia necesaria|
|---|---|
|CI-01|GitHub Actions ejecutado en la revisión publicada con todos los controles verdes|
|CI-02|Backend PostgreSQL, lint, tipado, migraciones, cobertura ≥85 % y 100 % en servicios críticos implementados|
|CI-03|Frontend, lint, tipos, cobertura ≥85 %, build, Playwright, contrato OpenAPI y TypeScript sincronizado|
|CI-04|Control automático previo a publicación y en CI de secretos, referencias no autorizadas y configuración insegura|
|CI-05|SEC-08 pendiente hasta validar auditorías Python, npm e imágenes. Identificar y corregir altas y críticas aplicables con solución compatible. Bloquear todo riesgo residual alto o crítico sin autorización expresa. Sin excepciones implícitas|
|CI-06|Workbox, probar soluciones compatibles o documentar impacto, mitigación y riesgo residual|
|CI-07|Regresión F0a…F0f, siete servicios, ambientes, aislamiento, persistencia tras recreación y recuperación|
|CI-08|Instalación nueva cronometrada en menos de 900 segundos, documentar condiciones|
|CI-09|Documentación consolidada, Git limpio y sincronizado, evidencias reales sin reducir umbrales ni silenciar fallos|
