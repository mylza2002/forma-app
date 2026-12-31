# F0f · Seguridad y observabilidad

## Criterios registrados antes de implementación

Validar con pruebas reales antes de cerrar. Mantener siete servicios, arquitectura, PR #1 en borrador, sin merge. Sin JWT, autenticación, permisos de negocio ni BR. HSTS definitivo pendiente de hosting y dominio. F0g exige autorización.

|ID|Requisito y comprobación prevista|
|---|---|
|SEC-01|Django y variables por ambiente, rechazo de configuración insegura y secretos|
|SEC-02|Nginx, CSP, cabeceras de seguridad, cookies, CSRF y ausencia de CORS externo|
|SEC-03|Docker sin privilegios, restricciones de escritura y redes, siete servicios saludables|
|SEC-04|Logs JSON correlacionados con Request ID, sin secretos ni datos personales en errores|
|SEC-05|Sentry backend y frontend opcional, por defecto apagado, pruebas sintéticas sin credenciales|
|SEC-06|Prometheus privado sin datos personales ni etiquetas libres|
|SEC-07|Caché PWA sin API, datos sensibles ni respuestas autenticadas|
|SEC-08|Auditar Python, Node e imágenes, analizar cuatro avisos Workbox y riesgo residual sin forzar incompatibilidades|
|SEC-09|Regresión y seguridad automatizadas, ≥85 % global backend y objetivo web ≥85 %, 100 % servicios críticos implementados|

## Resultados y reproducción

[ADR 0021](adr/0021-defensa.md) · [ADR 0022](adr/0022-telemetria.md) · [Protección de secretos](SECURITY.md) · [Operación](OPERATIONS.md).

|ID|Evidencia|Estado|
|---|---|---|
|SEC-01|[Suite de producción](../docker/scripts/test-backend.py) con check --deploy estricto, clave ausente, contraseña débil, hosts, TLS, documentación y semilla bloqueados. El selector HSTS se probó con valores sintéticos.|Superada|
|SEC-02|[Pruebas Django](../backend/tests/test_security.py) con CSRF activo en POST, PUT, PATCH y DELETE. [Chromium](../frontend/tests/navigation.spec.ts) verificó 403 correlacionado en ambos proxies, sin CORS externo y CSP restrictiva en Nginx.|Superada|
|SEC-03|[Compose](../docker/scripts/check-config.py) validó tres ambientes. Siete servicios healthy. [Sonda](../docker/scripts/verify-security.py) verificó UID sin privilegios y capacidades retiradas en los cuatro procesos de aplicación, raíz de solo lectura en los tres Python. Nginx pasó -t con raíz de solo lectura, tmpfs, sin capacidades ni privilegios adicionales.|Superada|
|SEC-04|La sonda envió un marcador aleatorio a través de Vite. El log JSON coincidió con el UUID de la cabecera y omitió el marcador. pytest verificó redacción de cabeceras, excepciones y respuestas.|Superada|
|SEC-05|[Prueba web](../frontend/tests/privacy.test.tsx) y pruebas Django con sustitutos de transporte e inicialización. SDK sentry-sdk 2.78.0 y @sentry/browser 10.78.3. Se comprobó configuración vacía, DSN sintética y rechazo de formato inválido. Sin credenciales ni envío real.|Superada|
|SEC-06|django-prometheus 2.5.0 escucha en 127.0.0.1:9100 dentro del backend. La sonda leyó forma_http_responses_total sin UUID ni marcador. Conexión rechazada desde frontend. /metrics devolvió 404 en Nginx.|Superada|
|SEC-07|Inspección de Cache Storage después de dos consultas a la API con worker activo. Solo rutas estáticas de la lista permitida. Configuración de telemetría con no-store. No hay sesiones reales en esta fase.|Superada|
|SEC-08|Se ejecutaron auditorías de bloqueos e imágenes. Ver hallazgos pendientes debajo.|Pendiente de remediación y validación en F0g|
|SEC-09|38 pruebas backend, cobertura 92,58 % (418 instrucciones, 31 sin cubrir). 10 Vitest, líneas 98,38 %, ramas 97,05 %, funciones 96,66 %, sentencias 98,48 %. Playwright 2 en Vite y 4 en Nginx. Ruff, Black, mypy, ESLint, Prettier, TypeScript y build correctos. Sin servicios críticos de negocio implementados a los que aplicar 100 %. Sin cambios de modelos ni de contrato.|Superada|

### PowerShell desde la raíz

Con el entorno de [desarrollo](../README.md) aprovisionado, usar:

```powershell
python docker/scripts/check-config.py
docker compose up -d --build --wait
docker build -f Dockerfile.backend --target runtime -t forma-runtime:f0f .
docker build -f Dockerfile.frontend --target build -t forma-build:foundation .
docker build -f Dockerfile.frontend --target production -t forma-proxy:foundation .
docker run --rm --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges:true -e FORMA_WEB_SENTRY_DSN=https://abc@o1.ingest.sentry.io/1 forma-proxy:foundation -t
python docker/scripts/test-backend.py --recovery
python docker/scripts/verify-security.py
python tools/api/contract.py
python docker/scripts/check-images.py
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
& ./docker/scripts/verify-web.ps1
docker compose ps
```

Pruebas iniciales detectaron tipos incompletos en el evento de Sentry y en Python. La prueba previa de producción reutilizaba una contraseña débil de pruebas. Se añadió la aserción de rechazo antes de probar la configuración válida con valores aleatorios. No se redujeron umbrales. El aviso de caché de pip en raíz de solo lectura no impidió pip check.

### Dependencias

```powershell
docker run --rm -v "${PWD}/backend/requirements:/req:ro" forma-tools:f0c sh -ec 'pip install --quiet --target=/tmp/audit pip-audit && cd /req && PYTHONPATH=/tmp/audit python -m pip_audit --no-deps --disable-pip -r runtime.txt -r dev.txt'
npm.cmd --prefix frontend audit --omit=dev
npm.cmd --prefix frontend audit
npm.cmd --prefix tools/api audit
grype db update
python docker/scripts/audit-images.py
```

pip-audit sobre ambos bloqueos completos no detectó vulnerabilidades conocidas. npm no reportó avisos de ejecución ni en tools/api. La auditoría completa del frontend volvió a reportar cuatro entradas moderadas en glob, minimatch, workbox-build y vite-plugin-pwa. Se trata de dos dependencias y su propagación por el árbol. [Cancelación de búsquedas](https://github.com/advisories/GHSA-3g3m-2fjr-6pw4), [consumo de recursos](https://github.com/advisories/GHSA-g3hv-75wg-m249) y [coincidencias inesperadas](https://github.com/advisories/GHSA-c859-jr93-m5j4) afectan el procesamiento de patrones y archivos. Se compila con patrones fijos sobre recursos públicos y entradas de Docker acotadas. Nginx recibe únicamente dist. Persiste riesgo en compilaciones con cambios de origen no confiable. Mantener compilaciones aisladas sin secretos, revisar cambios de patrones y repetir la auditoría al actualizar Workbox. No se aplicó la degradación forzada a vite-plugin-pwa 1.1.0.

### Imágenes y exposición residual

Docker Scout solicitó una sesión de usuario. Se utilizó Grype 0.124.0 para Windows amd64, con SHA-256 del ZIP comprobado contra el publicado por Anchore, base v6.1.11 del 29 de diciembre de 2026. [Auditoría](../docker/scripts/audit-images.py) sobre archivos temporales de imágenes locales. GRYPE_BIN admite la ruta absoluta al ejecutable. Las cantidades son coincidencias de paquetes y avisos. Puede haber duplicados entre imágenes y componentes. No establecen por sí solas que un servicio sea explotable.

|Imagen|Prefijo SHA-256|Críticas|Altas|Medias|
|---|---|---:|---:|---:|
|PostgreSQL|13549a9e842d|15|136|279|
|Redis|af882a19a8c1|4|36|86|
|Mailpit|1f1a10999bb1|0|9|3|
|Runtime Python|d39728ce67cf|6|105|220|
|Python desarrollo|83d14d9b38cb|6|105|220|
|Frontend Vite|58cf183d51a3|4|54|92|
|Build Node|45d903fd4533|4|54|92|
|Nginx|6a87ab064111|1|30|6|

**No desplegar estas imágenes en producción sin evaluar y remediar los hallazgos aplicables.** Grype señaló corrección disponible para zlib CVE-2026-4738 en Nginx y krb5 CVE-2024-37371 en Python y PostgreSQL. Priorizar validación con los avisos y backports de la distribución y reconstrucción con imágenes oficiales actualizadas compatibles, fijando nuevos digest y repitiendo escaneo y regresión antes de liberar. Redis y Node incluyen coincidencias críticas de libc y Perl que la base marca sin corrección aplicable o prevista. Mailpit es local. Las imágenes Node no se distribuyen con Nginx. Los servicios internos sin puertos públicos, capacidades reducidas y sistemas de archivos de solo lectura limitan exposición pero no corrigen paquetes. No se aceptaron excepciones de riesgo ni se modificaron versiones mayores.

La regresión de recuperación verificó persistencia de Beat y reconexión de Redis, con live 200 y ready 503 al detener cada dependencia en forma aislada. Ambas sondas regresaron a 200. Cuatro imágenes de aplicación pasaron la revisión de capas y usuarios. OpenAPI y TypeScript sincronizados, migración reversible sin cambios pendientes.

Verificación adicional con el SDK Python real en forma-runtime:f0f sin red, DSN sintética y transporte de memoria. Tras añadir contexto privado y observar un HTTP 500 se recibió un único evento con event_id, level, message y tags.request_id. No apareció el marcador privado. En forma-build:foundation se ejecutó sin red el comando de reproducibilidad de [F0e](F0E.md). El segundo dist fue idéntico incluso después de generar cobertura.
