# Historial

## F0g · Propuesta definitiva de desarrollo

Inventario OpenVEX, decisión temporal pendiente, pruebas de caducidad y reevaluación automática. Se mantiene el control estricto de producción. [Condiciones de cierre](docs/F0G.md).

## F0g.1 · Remediación de imágenes

[Análisis por CVE](docs/F0G1.md), validación de PostgreSQL 16.16 en tres distribuciones y etapa Bookworm sin gosu. Sin migraciones ni modificación del volumen existente. Cierre bloqueado.

## F0g · Cierre bloqueado

CI, controles de publicación, instalación aislada, recuperación y actualización de imágenes. [Matriz y hallazgos pendientes](docs/F0G.md). SEC-08 sigue abierto. Sin cambios de negocio ni migraciones.

## F0f · Aprobada, SEC-08 pendiente de F0g

Protección HTTP y Docker, eventos JSON, Sentry opcional, exportador Prometheus privado y pruebas de seguridad. [Resultados y riesgos de dependencias e imágenes](docs/F0F.md). Sin migraciones ni nuevas rutas de negocio.

## F0e · Aprobada

Estructuras de navegación, componentes, cliente HTTP tipado, PWA, proxy y séptimo servicio. [Matriz, pruebas y límites](docs/F0E.md). Sin cambios de modelo ni contrato.

## F0d · Aprobada tras verificar API-01…20

Salud REST, errores RFC 9457, paginación, Swagger local y tipos verificables. Sonda periódica configurable. [Resultados](docs/F0D.md).

## F0c · Backend aprobado

- Aprobación del cierre de F0b. Se preservó el volumen de desarrollo existente y se aplicaron permisos separados de aplicación y migración.
- Se incorporaron los tres documentos originales al repositorio por autorización expresa. El manifiesto sigue siendo local.
- Usuario personalizado, Argon2, reloj de negocio, migraciones, Gunicorn, tareas reales y comprobaciones de recuperación. Ver [resultados](docs/F0C.md).

## F0b · Infraestructura cerrada

- Compose aislado por ambiente, PostgreSQL, Redis con AOF y Mailpit de desarrollo.
- Bases sin privilegios para Python, Node y Nginx. Configuración de proxy y dos Dockerfiles por etapas.
- Comandos PowerShell y Makefile, verificaciones de redes, imágenes, configuración y persistencia. Ver [resultados](docs/F0B.md).

## F0a · Cierre documental

- Inicialización de Git y conservación exclusivamente local de las fuentes y su manifiesto SHA-256.
- Verificación de integridad y revisión de objetos alcanzables desde las ramas y referencias públicas del PR. Sin etiquetas publicadas.
- Aclaración del alcance público y requisito de controles previos a publicación para F0g.
- Convenciones, ADR, matriz de reglas y catálogo de pantallas.
- Registro de decisiones aprobadas y preguntas abiertas. Sin software ejecutable propio.
