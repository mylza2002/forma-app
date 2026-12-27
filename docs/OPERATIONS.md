# Operación · F0b

Usar Docker Desktop en modo Linux. Validado en linux/amd64 con Compose 5.8.1, PowerShell y Python local para los verificadores. GNU Make es opcional. Seguir la [instalación inicial](../README.md). init-local.ps1 genera una clave aleatoria con creación exclusiva. Conservar el archivo al recrear servicios. Cambiar el valor en .env no cambia una contraseña ya inicializada en un volumen.

## Ambientes

| Proyecto | Selección | Recursos |
|---|---|---|
| forma | docker-compose.yml y override automático | db, redis y mailpit. apps añade backend, worker, beat y frontend de desarrollo. |
| forma-test | -p forma-test -f docker-compose.yml -f docker-compose.test.yml | Datos sintéticos y volúmenes propios, sin puertos ni correo externo. |
| forma-prod | -p forma-prod -f docker-compose.yml -f docker-compose.prod.yml | Sin Mailpit, Vite, bind mounts ni puertos host. Nginx interno 8080. |

No mezclar nombres de proyecto ni reutilizar archivos .env entre ambientes. No fijar COMPOSE_PROJECT_NAME globalmente. La validación de producción usa valores sintéticos efímeros. Proveer externamente FORMA_PROD_DB_NAME, FORMA_PROD_DB_USER, FORMA_PROD_DB_PASSWORD y FORMA_PROD_ADMIN_PASSWORD al desplegar. Aprovisionar el rol de aplicación aparte. No arrancar producción hasta implementar y validar las aplicaciones y TLS.

En desarrollo reservar 127.0.0.1:5175 para Vite y 127.0.0.1:8026 para Mailpit. Se pueden cambiar mediante FORMA_FRONTEND_PORT y FORMA_MAILPIT_PORT. No publicar db:5432, redis:6379, backend:8100 o mailpit:1025. SENTRY_DSN vacío por defecto. Consultar [redes](ARCHITECTURE.md) y [persistencia](adr/0010-redis.md).

## Comandos desde la raíz

| Make | PowerShell |
|---|---|
| make config | python docker/scripts/check-config.py |
| make up o make infra-up | docker compose up -d --wait db redis mailpit |
| make ps | docker compose ps |
| make logs | docker compose logs -f |
| make down | docker compose down |
| make build | Los tres builds indicados debajo |
| make verify | Configuración más inspección de imágenes y nginx -t |
| make test | Verificación más ./docker/scripts/verify-infrastructure.ps1 |
| make lint | git diff --check y docker compose --profile apps config --quiet |

```powershell
docker compose --profile apps build backend frontend
docker build -f Dockerfile.frontend --target build -t forma-build:foundation .
docker build -f Dockerfile.frontend --target production -t forma-proxy:foundation .
python docker/scripts/check-images.py
docker run --rm forma-proxy:foundation -t
./docker/scripts/verify-infrastructure.ps1
```

Las sondas requieren los tres servicios activos y las imágenes construidas. Usan contenedores transitorios con el proceso de aplicación sustituido por un cliente técnico. Envían dos mensajes sintéticos. La inspección de capas usa espacio temporal local proporcional al tamaño de una imagen. Con originales locales compara sus hashes sin imprimirlos.

En F0c habilitar make migrate, seed y shell cuando existan sus comandos de gestión. Hoy fallan explícitamente. Equivalentes futuros con docker compose exec backend python manage.py seguido de migrate, seed_demo o shell. Nunca activar seed_demo en producción. No ejecutar down con borrado de volúmenes de desarrollo o producción.

Si un servicio falla, consultar docker compose ps y revisar localmente sus logs sin compartir secretos. Comprobar conflictos de puertos y espacio de disco antes de recrear contenedores. No usar limpiezas globales. La prueba de persistencia se documenta en [F0b](F0B.md). Medir instalación desde creación de .env, construcción, arranque y migraciones y semilla explícitas hasta disponibilidad funcional en F0g. Objetivo inferior a quince minutos.
