# Operación · F0e

Consultar [salud, frecuencia de Beat y Swagger](API.md) y [comandos de verificación](F0D.md).

Usar Docker Desktop en modo Linux. Validado en linux/amd64 con Compose 5.8.1, PowerShell y Python local para los verificadores. GNU Make es opcional. Seguir la [instalación inicial](../README.md). init-local.ps1 genera una clave aleatoria con creación exclusiva. Conservar el archivo al recrear servicios. Cambiar el valor en .env no cambia una contraseña ya inicializada en un volumen.

Ver [validación web](F0E.md). Vite recibe /api/ en 5175. Recrear frontend con `docker compose up -d --build --wait frontend` tras editar archivos locales.

## Ambientes

| Proyecto | Selección | Recursos |
|---|---|---|
| forma | docker-compose.yml y override automático | db, redis, mailpit, backend, worker, beat y frontend. |
| forma-test | -p forma-test -f docker-compose.yml -f docker-compose.test.yml | Datos sintéticos y volúmenes propios, sin puertos ni correo externo. |
| forma-prod | -p forma-prod -f docker-compose.yml -f docker-compose.prod.yml | Sin Mailpit, Vite, bind mounts ni puertos host. Nginx interno 8080. |

No mezclar nombres de proyecto ni reutilizar archivos .env entre ambientes. No fijar COMPOSE_PROJECT_NAME globalmente. La validación de producción usa valores sintéticos efímeros. Proveer externamente FORMA_PROD_DB_NAME, FORMA_PROD_HOSTS, FORMA_PROD_HSTS_POLICY, FORMA_PROD_SECRET_KEY, FORMA_PROD_MIGRATOR_PASSWORD, FORMA_PROD_DB_PASSWORD y FORMA_PROD_ADMIN_PASSWORD al desplegar. Ejecutar provision antes de migrar. No arrancar producción hasta implementar y validar las aplicaciones y TLS.

En desarrollo reservar 127.0.0.1:5175 para Vite y 127.0.0.1:8026 para Mailpit. Se pueden cambiar mediante FORMA_FRONTEND_PORT y FORMA_MAILPIT_PORT. No publicar db:5432, redis:6379, backend:8100 o mailpit:1025. SENTRY_DSN vacío por defecto. Consultar [redes](ARCHITECTURE.md) y [persistencia](adr/0010-redis.md).

## Comandos desde la raíz

| Make | PowerShell |
|---|---|
| make config | python docker/scripts/check-config.py |
| make infra-up | docker compose build db redis mailpit y docker compose up -d --wait db redis mailpit |
| make ps | docker compose ps |
| make logs | docker compose logs -f |
| make down | docker compose down |
| make build | Los tres builds indicados debajo |
| make verify | Configuración más inspección de imágenes y nginx -t |
| make test | python docker/scripts/test-backend.py |
| make recovery | python docker/scripts/test-backend.py --recovery |
| make up | docker compose up -d --build --wait |
| make lint | git diff --check, check-config.py y análisis en imagen test |

```powershell
docker compose build db redis mailpit backend frontend
docker build -f Dockerfile.frontend --target build -t forma-build:foundation .
docker build -f Dockerfile.frontend --target production -t forma-proxy:foundation .
python docker/scripts/check-images.py
docker run --rm forma-proxy:foundation -t
./docker/scripts/verify-infrastructure.ps1
```

Las sondas requieren los tres servicios activos y las imágenes construidas. Usan contenedores transitorios con el proceso de aplicación sustituido por un cliente técnico. Envían dos mensajes sintéticos. La inspección de capas usa espacio temporal local proporcional al tamaño de una imagen. Con originales locales compara sus hashes sin imprimirlos.

Usar make provision y make migrate, equivalentes a python docker/scripts/database.py provision y python docker/scripts/database.py migrate. make seed y make shell invocan docker compose exec backend python manage.py seguido de seed_demo o shell. Ver [procedimiento](F0C.md). Nunca activar seed_demo en producción. No ejecutar down con borrado de volúmenes de desarrollo o producción.

Si un servicio falla, consultar docker compose ps y revisar localmente sus logs sin compartir secretos. Comprobar conflictos de puertos y espacio de disco antes de recrear contenedores. No usar limpiezas globales. La prueba de persistencia se documenta en [F0b](F0B.md). Medir instalación desde creación de .env, construcción, arranque y migraciones y semilla explícitas hasta disponibilidad funcional en F0g. Objetivo inferior a quince minutos.

## Observabilidad F0f

SENTRY_DSN activa el backend y FORMA_WEB_SENTRY_DSN configura solo el navegador en Nginx. Ambos vacíos por defecto. Tras rotar recrear los procesos afectados y verificar la salud. Nunca colocar tokens de gestión en estas variables. Correlacionar X-Request-ID con el campo request_id en la salida local del backend o del proxy. No usar esos valores como etiquetas de métricas. Ver [pruebas y comandos](F0F.md).

### PostgreSQL sin privilegios iniciales

Desde F0g.1 construir db en cada ambiente antes de iniciar servicios. En una instalación existente, antes de sustituir el contenedor verificar respaldo y ejecutar `docker compose exec -T --user postgres db sh -ec 'test -w "$PGDATA" && test -r "$PGDATA/PG_VERSION" && test -w /var/run/postgresql'`. Si falla, detener la actualización y revisar propietario y ACL. No eliminar el volumen. Las pruebas con variantes solo se realizan con el ejecutor desechable de [F0g.1](F0G1.md).
