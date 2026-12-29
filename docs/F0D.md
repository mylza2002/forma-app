# F0d · Evidencias y reproducción

F0c aprobada. Sin nuevas migraciones ni dependencias Python. [API](API.md), [ADR 0015](adr/0015-api.md), [0016](adr/0016-contrato.md) y [0017](adr/0017-sonda.md). Implementación en backend/apps/core/api, availability.py y backend/config. [Pruebas](../backend/tests/test_api.py), [recuperación](../docker/scripts/recovery.py), [generador](../tools/api/contract.py) y [bloqueo](../tools/api/package-lock.json).

## Comandos ejecutados desde la raíz en PowerShell

```powershell
docker compose build backend
docker compose up -d --wait
python docker/scripts/check-config.py
python docker/scripts/check-images.py
python docker/scripts/test-backend.py --recovery
python tools/api/contract.py --write
python tools/api/contract.py
docker compose exec -T backend python manage.py health web
docker compose exec -T backend python manage.py health ready
docker compose ps
```

Usar --write solo para regenerar (make openapi). Para verificar sin escribir usar el último comando de contrato (make check-contract). Requiere Docker. Generación en contenedores sin red después del build. El ensayo de recuperación interrumpe exclusivamente dependencias del entorno efímero de pruebas.

|Criterio|Comando o procedimiento|Esperado|Observado|Estado|
|---|---|---|---|---|
|API-01|test-backend.py, test_api|DRF cerrado|Acceso predeterminado denegado|Superada|
|API-02|health web y Chromium|Rutas v1 accesibles|Dos GET publicados|Superada|
|API-03|--recovery|Vida independiente|200 sin Redis y sin PostgreSQL por separado|Superada|
|API-04|--recovery y health ready|Detectar fallo y recuperación|503 en cada caída, 200 al recuperar|Superada|
|API-05|test_api y --recovery|Sin detalles sensibles|Respuesta mínima y mensajes controlados|Superada|
|API-06|test_api|RFC 9457 y correlación|Códigos y UUID coincidentes, incluida ruta desconocida|Superada|
|API-07|test_api|20 por defecto, máximo 100|Límite, segunda página y tamaño cero comprobados|Superada|
|API-08|contract.py --write|Esquema válido sin advertencias|OpenAPI 3.0.3, versión 1.0.0, dos rutas|Superada|
|API-09|[Swagger local](API.md) y test-backend.py|Interfaz local y cierre en producción|Chromium headless mostró ambas operaciones, JSON idéntico al versionado, rutas y recursos 404 en producción|Superada|
|API-10|contract.py|Tipos válidos|tsc --strict --noEmit --lib es2022 correcto|Superada|
|API-11|contract.py en copia temporal|Detectar diferencias|Añadir un espacio a cada artefacto produjo salida no cero y ambos nombres. Originales sincronizados|Superada|
|API-12|test-backend.py --recovery y revisión documental|Regresión verde y cobertura ≥85 %|32 pruebas, 91,54 % y documentación enlazada|Superada|

## Regresión

Proyecto aislado forma-ci-a462809f350f. 19 pruebas previas y 13 nuevas. 331 instrucciones, 28 sin cubrir. Ruff correcto, Black 32 archivos sin cambios, mypy 31 sin errores. Una ejecución inicial falló al cerrar manualmente una respuesta de archivo en una prueba sin base. Se corrigió consumiendo el flujo y se repitió la suite completa. pip check, migraciones de ida y vuelta, ausencia de cambios de modelo, validación de despliegue y bloqueo de seed en producción correctos.

Worker recuperó tareas tras reinicio, Beat conservó estado y se verificó reconexión a Redis y reintento. Configuración de tres ambientes válida, sonda desactivada por defecto en producción y período observado de 15 s en desarrollo con expiración de 14 s. Cuatro imágenes revisadas sin incidencias. Backend, worker, beat, db, redis y mailpit saludables. npm ci y npm ls --depth=0 desde tools/api confirmaron las versiones bloqueadas, auditoría sin vulnerabilidades reportadas.

F0e requiere aprobación para iniciar React, Vite, Tailwind, TanStack Query y PWA. Validar compilación, renderizado, accesibilidad y exclusión de datos sensibles de cachés. Sin modo sin conexión. Integración continua y arranque integral en F0g.

## Condición de cierre adicional

API-01…20 superadas. Cierre aprobado. Regresión con `python docker/scripts/test-backend.py --recovery` en forma-ci-16cc4ac7b6b7. La repetición de `python docker/scripts/test-backend.py` dio 35 aprobadas, cobertura 91,52 % (342 instrucciones, 29 sin cubrir), Ruff, Black y mypy correctos. Se ejecutaron las 32 pruebas anteriores y tres nuevas en tests/test_api.py (test_wire_types, test_stable_pages, test_url_inventory). Producción bloqueó las rutas de documentación. `python tools/api/contract.py` dos veces sin diferencias. API-16 ahora ordena por clave primaria al faltar orden, desempata por esa clave y rechaza orden aleatorio. Las listas en memoria conservan el orden de entrada.

|ID|Criterio|Resultado observado|Estado|
|---|---|---|---|
|API-13|Permisos seguros por defecto|Vista sin configuración, 403|Superada|
|API-14|Swagger y esquema por ambiente|Acceso local y 404 en producción|Superada|
|API-15|Serialización consistente|JSON de fechas, UUID, decimal, nulos y booleanos|Superada|
|API-16|Límites y orden determinista|Páginas con empates en PostgreSQL|Superada|
|API-17|Request ID|UUID por petición y correlación|Superada|
|API-18|Errores sin información sensible|Fallos HTTP y validación|Superada|
|API-19|Contrato TS reproducible|Dos generaciones comparadas con Git|Superada|
|API-20|Sin endpoints funcionales|Inventario de rutas permitidas|Superada|
