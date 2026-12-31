# F0e · Cimientos del frontend y PWA

Criterios registrados antes de implementar. Seguir especificación, HTML y PDF originales. No implementar autenticación, pantallas funcionales ni BR, ni contar bases como pantallas. PR #1 en borrador sin merge. Detenerse antes de F0f.

- WEB-01 React 18, TS estricto, Vite, Tailwind, Query, RHF, Zod, Recharts y módulos por dominio. npm ci y builds reproducibles.
- WEB-02 Diseño original, móvil y escritorio, modos claro y oscuro, componentes propios accesibles y estados de carga, error, vacío y confirmación.
- WEB-03 Navegación base para los tres roles sin operaciones de negocio.
- WEB-04 Cliente HTTP central tipado desde OpenAPI, errores y Request ID, proxy de mismo origen en 5175.
- WEB-05 vite-plugin-pwa, manifiesto e iconos. Solo recursos estáticos públicos en caché, sin datos personales, autenticados ni modo offline.
- WEB-06 Vitest, Testing Library, cobertura funcional ≥85 %, lint y Playwright.
- WEB-07 Siete servicios saludables, pruebas de regresión, documentación, ADR y evidencias.

## Matriz de verificación

|ID|Comprobación y evidencia|Estado|
|---|---|---|
|WEB-01|[Manifiesto](../frontend/package.json) con versiones exactas y [bloqueo](../frontend/package-lock.json). npm ci en Windows y Linux. tsc estricto y Vite en la etapa build. Recompilación idéntica tras acotar Tailwind.|Superada|
|WEB-02|[Vitest](../frontend/tests/web.test.tsx) comprobó carga, fallo, reintento, vacío y decisiones del diálogo. [Chromium](../frontend/tests/navigation.spec.ts) verificó foco, teclado y ancho sin desbordamiento en 375 oscuro y 1280 claro. No constituye certificación WCAG.|Superada|
|WEB-03|Tres accesos y rutas base, recarga de secciones, selección aria-current y regreso. Sin cambios en el recuento funcional.|Superada|
|WEB-04|health/ready devolvió 200 y X-Request-ID en ambos proxies. Se probaron respuesta inválida, problema sin filtrar detalle y caída de red. Sin cambios en OpenAPI ni migraciones.|Superada|
|WEB-05|Manifiesto standalone e icono accesible. Tras activar el worker y consultar ambas sondas en Nginx, Cache Storage solo contenía recursos públicos admitidos. No se utilizan cuentas reales.|Superada|
|WEB-06|8/8 Vitest, cobertura 53/53 sentencias, 31/31 ramas, 25/25 funciones y 49/49 líneas según [alcance](TESTING.md). ESLint 10 y Prettier correctos. Playwright 2/2 Vite y 3/3 Nginx.|Superada|
|WEB-07|Compose validado para tres ambientes, siete servicios healthy, nginx -t correcto. [Backend](F0D.md) 35/35, 91,52 %, contrato sincronizado.|Superada|

## Reproducción en PowerShell

Partir del desarrollo aprovisionado según [README](../README.md). Se usaron npm 11.21.3, Node 22.19.0 en Windows y Node 24.24.0 en Docker. Para Playwright se utilizó Chromium headless instalado localmente. En una máquina nueva instalarlo con `npx.cmd playwright install chromium` dentro de frontend.

```powershell
python docker/scripts/check-config.py
python tools/api/contract.py
python docker/scripts/test-backend.py --recovery
Set-Location frontend
npm.cmd ci
npm.cmd run lint
npm.cmd run build
npm.cmd test
npm.cmd audit --omit=dev
Set-Location ..
docker compose build frontend
docker compose up -d --wait
docker compose ps
docker build -f Dockerfile.frontend --target build -t forma-build:foundation .
docker build -f Dockerfile.frontend --target production -t forma-proxy:foundation .
docker run --rm forma-proxy:foundation -t
& ./docker/scripts/verify-web.ps1
```

El [verificador](../docker/scripts/verify-web.ps1) arranca un Nginx efímero en loopback conectado a forma_app y lo detiene al terminar. FORMA_CHROMIUM permite indicar un ejecutable instalado. Para revisión manual abrir http://127.0.0.1:5175, recorrer los accesos con Tab y Enter, cambiar de sección y volver con FORMA. Ver [estructura](FRONTEND.md), [ADR 0018](adr/0018-web.md), [0019](adr/0019-pwa.md) y [0020](adr/0020-bloqueo-web.md).

Rollup retiró dos anotaciones no interpretables de comentarios de Zod durante la compilación. El registro de pruebas mostró un aviso de color de consola. Las pantallas de producto, el control de acceso real y los datos de negocio continúan fuera de alcance.

## Regresión de infraestructura y reproducibilidad

```powershell
docker run --rm --network none forma-build:foundation sh -ec 'npm run lint && npm test && cp -r dist /tmp/first && npm run build && diff -qr /tmp/first dist && echo IDENTICAL'
python docker/scripts/check-images.py
& ./docker/scripts/verify-infrastructure.ps1
```

El primer diff descubrió diferencias de CSS y artefactos derivados tras generar cobertura. Se limitó el escaneo de Tailwind a TS, TSX e index.html. Resultado final IDENTICAL sin red. Se verificaron las capas y usuarios de python (forma), frontend y build (node) y proxy (nginx), sin coincidencias con archivos privados. Backend y worker accedieron a PostgreSQL, Redis y SMTP. Beat accedió a PostgreSQL y Redis. Frontend no resolvió los servicios de datos ni Mailpit y se bloquearon conexiones directas a 5432 y 6379.

Auditoría final con npm audit --omit=dev sin avisos. La auditoría completa mantiene cuatro avisos moderados de compilación descritos en ADR 0020. Se repitieron las cinco ejecuciones Playwright sobre las imágenes finales sin fallos.
