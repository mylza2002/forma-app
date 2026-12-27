# F0b · Evidencia de infraestructura

Ejecución local en Docker Desktop linux/amd64, Compose 5.8.1. El perfil apps se usa para resolver configuración, construir bases y ejecutar verificadores transitorios. No hay código Django, Celery ni React en estas imágenes.

## Versiones confirmadas

Se consultaron los catálogos oficiales en Docker Hub y docker buildx imagetools inspect para cada etiqueta. Se descargó cada referencia con docker pull --quiet usando etiqueta y digest, y se verificó amd64 con docker image inspect. Sin cambios respecto a las seis versiones candidatas. Revisar mantenimiento y compatibilidad de librerías al resolver cada bloqueo en su subfase.

| Etiqueta | Digest del índice |
|---|---|
| postgres:16.16-bookworm | sha256:13549a9e842d6c688c77087e518976f54fa998fb961eeb642e9f86ff0af27caa |
| redis:8.2.13-bookworm | sha256:af882a19a8c1a631440473ac3442aa399d0c3440a8f2634e74f3e8926d8038a8 |
| axllent/mailpit:v1.35.1 | sha256:1f1a10999bb1ff72519f4d2693b1e08d878dd90f3beeb6abb5ecf1889f960721 |
| python:3.12.16-slim-bookworm | sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2 |
| node:24.24.0-bookworm-slim | sha256:57701ab7c5e907b8a28c043c4ae5dad66156fc2016bc05602f07d688cf2c0202 |
| nginx:1.30.9-alpine | sha256:83cc137be6094da4a311e2882a048eb15d463ff06250f4c05dd611d27468bdce |

Resultados locales de docker image inspect. Los identificadores de construcción locales pueden variar con los metadatos de BuildKit.

| Imagen :foundation | ID local SHA-256 | UID | Capas |
|---|---|---|---|
| forma-python | a4acf7a7029c38464a988457af682e7c422cab91f24c73680437f6aeae8feb2f | 10001 | 6 |
| forma-frontend | 579c2d5526e2370155e55f9a69025dfb1af6f1b71f10f6c9e0aa40626da47764 | 1000 | 7 |
| forma-build | f9c1ab6385e34242ccabe74ae978cfb1b0099fea4490ec0703bff449b6bc0103 | 1000 | 7 |
| forma-proxy | 53265d721b9114e50b6bc803d4f758b6bf1b13ae2c42a920d12c7ecad7f9b117 | 101 | 9 |

## Matriz

Los comandos agrupados corresponden a los pasos de [operación](OPERATIONS.md). C ejecuta `python docker/scripts/check-config.py` con config --quiet y --format json por ambiente. R ejecuta `./docker/scripts/verify-infrastructure.ps1`. P corresponde al ensayo SQL inferior. No se almacenan modelos con credenciales expandidas.

| ID | Comando | Esperado | Resultado y evidencia | Estado | Responsable |
|---|---|---|---|---|---|
| INF-01 | C | Desarrollo completo | 7 servicios, 3 redes, 2 publicaciones loopback | Superada | F0b |
| INF-02 | C | Pruebas aisladas | forma-test, 6 servicios, sin puertos ni Mailpit | Superada | F0b |
| INF-03 | C | Producción separada | forma-prod, 6 servicios, target production, sin montajes bind, sin publicación, credenciales separadas | Superada | F0b |
| INF-04 | buildx imagetools inspect, pull e image inspect | 6 índices compatibles | Tabla superior y versiones ejecutadas coincidentes | Superada | F0b |
| INF-05 | Tres builds de OPERATIONS y docker run --rm forma-proxy:foundation -t | Etapas disponibles válidas | 4 imágenes y sintaxis Nginx válida | Superada | F0b |
| INF-06 | docker compose ps y P | PostgreSQL saludable y SQL | healthy, 16.16, INSERT y SELECT | Superada | F0b |
| INF-07 | R y P | PONG y recuperar clave | 8.2.13, valor test-101027, AOF everysec, noeviction, 268435456 bytes | Superada | F0b |
| INF-08 | R | Entrega por SMTP | Mailpit 1.35.1 recibió dos mensajes por ejecución y la API encontró ambos | Superada | F0b |
| INF-09 | R | Acceso autorizado y bloqueo del frontend | TCP db y Redis desde tres sondas, correo desde dos. DNS interno inaccesible al frontend y conexiones a IP 5432 y 6379 bloqueadas | Superada | F0b |
| INF-10 | P | Mismo registro tras recrear | Contenedor c16b68142a09 cambiado a d10a273217c6, lectura 101027 | Superada | F0b |
| INF-11 | docker network inspect forma_data forma_app forma_mail y R | Redes propias | data interna, app y mail separadas. Sin miembros externos | Superada | F0b |
| INF-12 | docker volume ls y C | Persistencia por proyecto | postgres_data y redis_data separados en forma y forma-test, beat_data propio. Producción solo validada en configuración | Superada | F0b |
| INF-13 | ./docker/scripts/check-ports.ps1 | Enlace exclusivo disponible antes de arrancar | Loopback 5175 y 8026 disponibles | Superada | F0b |
| INF-14 | docker ps -a antes y después | Coexistencia sin conflictos | Proyecto vecino activo en 8000 y 5432 con mismos IDs. Auxiliar 8011 activo con ID distinto, causa desconocida. Sin acciones sobre ellos | Superada | F0b |
| INF-15 | python docker/scripts/check-images.py | Sin rutas privadas, archivos locales idénticos ni claves sensibles de entorno | 29 capas inspeccionadas. No es un escáner general de secretos | Superada | F0b |
| INF-16 | docker compose top y docker run --rm --entrypoint sh con id por base | Usuarios sin privilegios | Bases con UID de tabla, PostgreSQL y Redis 999, Mailpit 10001 | Superada | F0b |
| INF-17 | make config lint ps test y comandos PowerShell | Equivalencia de comprobaciones disponibles | GNU Make 4.4.1 temporal, salida 0. No se usó make down en desarrollo | Superada | F0b |
| INF-18 | C | Sin desarrollo en producción | Sin Mailpit, Vite, binds o SMTP local | Superada | F0b |
| INF-19 | C, docker compose up -d --wait db redis mailpit | Sin migrate ni seed implícitos | Ningún comando de arranque los incluye | Superada | F0b |
| INF-20 | git diff --check y verificación de enlaces | Documentación y decisiones disponibles | ADR 0005–0010 y procedimientos | Superada | F0b |

## P · Persistencia en proyecto de pruebas

Se comprobó previamente que no existían volúmenes forma-test. El siguiente registro de comandos documenta la ejecución inicial. Para repetir usar un proyecto de pruebas nuevo y comprobar antes que no tenga recursos. No reutilizar la tabla ya existente.

```powershell
$t = @('compose','-p','forma-test','-f','docker-compose.yml','-f','docker-compose.test.yml')
docker @t up -d --wait db redis
docker @t ps -q db
docker @t exec -T db psql -U forma_test -d forma_test -v ON_ERROR_STOP=1 -c "CREATE TABLE inf10 (id int primary key); INSERT INTO inf10 VALUES (101027);"
docker @t exec -T redis redis-cli -n 1 SET inf10 test-101027 EX 3600
docker @t up -d --force-recreate --wait db redis
docker @t ps -q db
docker @t exec -T db psql -U forma_test -d forma_test -Atc "SELECT * FROM inf10;"
docker @t exec -T redis redis-cli -n 1 GET inf10
docker @t exec -T redis redis-cli CONFIG GET maxmemory maxmemory-policy appendfsync appendonly
docker @t down
```

Se conservaron ambos volúmenes de pruebas. También se verificó la separación lógica con una clave temporal en Redis 1 ausente de Redis 0.

## Alcance diferido

| Comprobación | Estado | Responsable |
|---|---|---|
| INF-05/09/16/19 · Gunicorn, migraciones, tarea real, latido y exclusión de Beat | Diferida | F0c |
| INF-09 · Salud HTTP y disponibilidad tras migrar | Diferida | F0d |
| INF-05/09/16/18 · Vite, SPA, proxy con aplicación real y build final | Diferida | F0e |
| INF-15 · Auditoría automatizada de publicación y CI | Diferida | F0g |
| Siete servicios de desarrollo e instalación completa inferior a 15 minutos | Diferida | F0g |

La primera inspección combinada de builds terminó con código 1 al buscar make dentro de las bases mínimas y listar el futuro directorio SPA ausente. Los builds habían finalizado. Se repitieron por separado nginx -t y la verificación de imágenes correctamente. No se instalaron herramientas de desarrollo en Nginx.
