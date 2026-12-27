# 0001 · Monolito modular

Aceptado como diseño en F0a. La SPA y una futura app móvil necesitan el mismo contrato. Se mantiene Python 3.12, Django 5, DRF, PostgreSQL 16, Celery y Redis en un monolito con límites por dominio. React 18 consume REST versionado y tipos generados desde OpenAPI. Esto permite transacciones locales y exige mantener el esquema sincronizado. Los procesos web y de tareas se escalan por separado.
