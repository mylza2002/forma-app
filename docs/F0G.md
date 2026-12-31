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

## Evidencia y reproducción

[Actions de 09fb79a](https://github.com/mylza2002/forma-app/actions/runs/52800204261) y [ejecuciones por revisión](https://github.com/mylza2002/forma-app/actions/workflows/forma.yml). Consultar siempre la revisión del [PR 1](https://github.com/mylza2002/forma-app/pull/1). Los resultados de una ejecución no se heredan. La [primera ejecución](https://github.com/mylza2002/forma-app/actions/runs/52632489477) falló por resolución DNS. Ahora se exige resolver backend, probar aislamiento por nombre y bloquear conexión directa por IP. [El segundo fallo](https://github.com/mylza2002/forma-app/actions/runs/52799396474) exigió actualizar sqlite-libs de r1 a r2.

|ID|Resultado observado|Estado|
|---|---|---|
|CI-01|El control de imágenes es obligatorio incluso sin solución publicada|Bloqueado|
|CI-02|PostgreSQL aislado, 38 pruebas, 92,58 %, sin migraciones pendientes, lint y tipado correctos. Recuperación real de Worker, Redis y estado Beat. Sin servicios críticos de negocio implementados a los que aplicar 100 %|Superado en local y Actions 09fb79a|
|CI-03|10 Vitest, cobertura de líneas 98,38 %, tipos, lint y doble build en Actions. Playwright en Actions 2 en Vite y 4 en Nginx. Confirmar integración de la punta en Actions|Superado en 09fb79a|
|CI-04|Hooks activos sobre índice e historial, Gitleaks sin detecciones en el envío, pruebas negativas y configuración en publication|Superado|
|CI-05|Consultar análisis inferior y [SEC-08](F0F.md)|Bloqueado|
|CI-06|Revisión de compatibilidad y mitigación documentadas abajo|Superado con riesgo moderado|
|CI-07|Siete servicios saludables. Backend y worker accedieron a PostgreSQL, Redis y SMTP, beat a datos y broker. Frontend aislado por DNS e IP de 5432, 6379 y 1025. Redacción, métricas privadas y Request ID verificados. Recuperación con live 200 y ready 503 hasta recuperar 200|Regresión automatizada superada en 09fb79a, salvo CI-05|
|CI-08|Windows Docker Desktop con caché 30,08 s. [Ubuntu 24.04 nuevo](https://github.com/mylza2002/forma-app/actions/runs/52800204261/job/163435589126) 48,32 s. Proyecto independiente y persistencia tras recrear DB en ambos|Superado|
|CI-09|Documentación actualizada. Verificar limpieza y sincronización al entregar|Ver estado final en PR 1|

Con Git, Python, PowerShell, Docker Compose y Node instalados según [operación](OPERATIONS.md), ejecutar desde raíz. El cronómetro cubre instalación del proyecto hasta disponibilidad HTTP. No incluye instalar herramientas del host ni verificar persistencia posterior. El script usa puertos libres y elimina exclusivamente su proyecto desechable. Para las comprobaciones sobre desarrollo preparar primero el entorno y las migraciones según README.

~~~powershell
python tools/ci/test_publication.py
python tools/ci/publication.py
python docker/scripts/check-config.py
python tools/ci/install_check.py
python tools/api/contract.py
python docker/scripts/test-backend.py --recovery
python tools/ci/deps.py
npm --prefix frontend ci
npm --prefix frontend run lint
npm --prefix frontend test
npm --prefix frontend run build
docker compose up -d --build --wait
docker compose ps
python docker/scripts/verify-security.py
./docker/scripts/verify-infrastructure.ps1
./docker/scripts/verify-web.ps1
make build
docker build -f Dockerfile.backend --target runtime -t forma-runtime:f0f .
grype db update
python docker/scripts/audit-images.py --gate
~~~

Para versiones de herramientas y auditoría Python reproducir [el workflow](../.github/workflows/forma.yml). Trazabilidad de regresión por origen en [contribución](../CONTRIBUTING.md), [infraestructura](F0B.md), [backend](F0C.md), [API](F0D.md), [web](F0E.md) y [seguridad](F0F.md). No se repitieron operaciones sobre finanzas. Sin cambios de negocio, contrato ni migraciones.

## Riesgos

Se mantienen los cuatro avisos moderados de construcción descritos en [F0f](F0F.md). Incluso vite-plugin-pwa 2 mantiene Workbox 7.4.1 con glob ^11.0.1. No se forzó una degradación ni un salto incompatible. npm audit de ejecución limpio. Revisar los tres identificadores al cambiar Workbox. Los avisos nuevos moderados sin revisar y los altos o críticos bloquean CI.

Grype compara los paquetes efectivos de ocho imágenes. El conteo por severidad usa pares paquete y aviso, sin sumar imágenes como si fueran vulnerabilidades únicas. La etiqueta fixed indica una versión corregida en el catálogo, sin acreditar que sea instalable en esa distribución. Por ejemplo, contrastar [CVE-2024-37371](https://security-tracker.debian.org/tracker/CVE-2024-37371) con libkrb5-3 1.20.1-2+deb12u5. Conservar la alerta hasta comprobar versión y procedencia exactas. Consultar [ADR 23](adr/0023-ci.md) y [ADR 24](adr/0024-imagenes.md).

### Comparación de escaneos sobre 09fb79a

[Trabajo de integración](https://github.com/mylza2002/forma-app/actions/runs/52800204261/job/163435589364). Pasaron los controles previos, incluidas seis ejecuciones Playwright. Solo falló Grype. pip-audit limpio en el trabajo backend. Se muestran críticos / altos.

|Imagen|Local 29 dic 2026|CI 30 dic 2026|
|---|---|---|
|PostgreSQL 16.16 Bookworm|15 / 136|14 / 122|
|Redis|0 / 1|0 / 6|
|Mailpit|0 / 0|0 / 5|
|Python runtime y desarrollo, cada una|0 / 2|0 / 7|
|Node desarrollo y build, cada una|0 / 0|0 / 5|
|Nginx antes de retirar curl|0 / 15|0 / 20|

La base del 29 indicaba una crítica y ocho altas con posible solución en PostgreSQL (krb5, OpenSSL y util-linux). La del 30 no identificó correcciones en ninguna de las ocho imágenes. Los cambios de catálogo no demuestran remediación. Permanecen alertas sobre glibc, bibliotecas GCC, BusyBox, TLS, Redis y sqlite-libs. Esta última es dependencia de Python, sin uso de SQLite como motor de datos. Mantener redes aisladas, servicios internos sin publicar, compilaciones sin secretos y procesos sin privilegios. Estas medidas no eliminan el riesgo de indisponibilidad o compromiso ante entradas manipuladas.

Se retira curl de Nginx y se amplía el listado de cada ejecución a todos los identificadores altos y críticos. Revisar el registro de la punta para decidir por paquete, versión y exposición. Se recomienda evaluar otra base PostgreSQL 16 sobre recursos aislados, revisar avisos del distribuidor y repetir Grype con catálogo actualizado. No hay excepciones concedidas. Permanecen bloqueados SEC-08, CI-05 y CI-01. El resultado final de la punta se enlaza en el PR para evitar generar otra revisión por documentar su propio identificador.

Tras retirar curl, Grype local del 29 registró 0 críticos y 0 altos en Nginx f8e052c9721d. Playwright volvió a pasar 2/2 y 4/4, con los siete servicios saludables.

## F0g.1 autorizada · criterios previos

SEC-08, CI-01 y CI-05 bloqueados. Sin cierre de F0g ni de Fase 0, merge o F1. PR 1 en borrador. No tocar finanzas ni eliminar o reinicializar almacenamiento persistente.

- IMG-01 reconstruir los 14 pares críticos y 122 altos de PostgreSQL por CVE, imagen, paquete, versión, aplicabilidad, impacto, corrección, mitigación y riesgo residual.
- IMG-02 contrastar Grype con Trivy y avisos oficiales. Distinguir duplicados y falsos positivos solo con evidencia.
- IMG-03 evaluar variantes oficiales PostgreSQL 16 sin cambiar stack ni versiones mayores. Priorizar seguridad, compatibilidad y estabilidad. Registrar versiones, digests y ADR.
- IMG-04 probar extensiones, migraciones, permisos, persistencia, recuperación y compatibilidad en recursos desechables.
- IMG-05 repetir auditorías, regresión y Actions. Sin rebajar umbrales, excepciones injustificadas ni aceptar riesgos altos o críticos sin autorización expresa. Recomendar tratamiento de riesgos abiertos.

[Evidencias F0g.1 y matriz individual](F0G1.md). Se mantiene el bloqueo de SEC-08, CI-01 y CI-05.

## Condiciones definitivas de cierre dentro de F0g

Antes de implementar se registra la autorización para completar VEX, corregir lo compatible y reevaluar automáticamente sin nuevas subfases. Separar desarrollo de producción. Mantener las auditorías y el bloqueo estricto de producción. Proponer una aceptación temporal, limitada y revocable para desarrollo con impacto y mitigación de los riesgos sin solución. Entregar requisitos, riesgos, condiciones de merge del PR 1, viabilidad de F1 y límites de producción en una decisión conjunta. No hay todavía aceptación, cierre, merge ni inicio de F1.

## Propuesta definitiva

Regresión e instalación en [Actions](https://github.com/mylza2002/forma-app/actions/workflows/forma.yml), evidencia de la revisión publicada en [PR 1](https://github.com/mylza2002/forma-app/pull/1). Ver [política](SECURITY.md). CI-02/03/04/06/07/08/09 cuentan con evidencia de ejecución, con la auditoría de imágenes tratada por separado. SEC-08, CI-01 y CI-05 siguen bloqueados hasta aceptación y nueva ejecución satisfactoria para desarrollo. Producción exige resolver su auditoría estricta independientemente del cierre de desarrollo.

Una sola decisión puede aprobar la política temporal, condicionar el cierre de F0g y F0 de desarrollo a cinco trabajos verdes en la punta y autorizar iniciar F1 tras ese cierre. Antes del merge exigir publication, install, backend, frontend e integration como controles obligatorios de main, confirmar sincronización y revisión del PR y obtener autorización expresa de merge. Conservar el PR en borrador hasta esa decisión. F1 abarca cuentas, invitaciones, autenticación segura, suspensión, gestión de usuarios y valoración mínima conforme al contrato. Sin datos reales ni despliegue de producción.

## Aceptación del titular · 30 de diciembre de 2026

Aceptados exclusivamente los riesgos residuales del inventario 4f3f66f con huella 9957b849d9feb5229496f46c4b1c1e14eb48b60694c06a455aa137c4b67f2e0e hasta 2027-01-29 00:00 UTC exclusivo. Solo desarrollo y CI aislados con datos sintéticos sin exposición pública. Los tres casos sin ruta de ejecución siguen diferenciados de los riesgos aceptados. No se incluyen hallazgos nuevos ni producción. Caducidad y reevaluación según SECURITY. La autorización de cierre y merge requiere cinco trabajos verdes, siete servicios operativos, documentación, Git limpio sincronizado y restricciones de producción intactas. SEC-08, CI-05 y CI-01 de desarrollo sujetos a esa ejecución. Producción sigue bloqueada. Solo tras merge y CI verde en main se activa F1 en rama nueva con BR-01…06, criterios previos y entrega única.
