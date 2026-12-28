# F0c · Backend técnico en revisión

## Ejecución y evidencias

Desde la raíz, seguir [README](../README.md) para desarrollo. Requisitos de verificación local en [OPERATIONS](OPERATIONS.md). Los siguientes comandos se ejecutaron en PowerShell. La última prueba produce fallos deliberados exclusivamente en un proyecto desechable. Los comandos de pruebas crean una base nueva por ejecución y no necesitan datos previos.

```powershell
python docker/scripts/check-config.py
docker compose ps
docker compose top
docker compose exec -T backend python manage.py check
docker compose exec -T backend python manage.py makemigrations --check --dry-run
docker compose exec -T backend python manage.py health ready
docker compose exec -T backend python manage.py seed_demo
python docker/scripts/check-images.py
docker run --rm forma-proxy:foundation -t
./docker/scripts/verify-infrastructure.ps1
python docker/scripts/test-backend.py --recovery
```

T corresponde a [test-backend.py](../docker/scripts/test-backend.py), también disponible con make test. R añade --recovery e invoca [recovery.py](../docker/scripts/recovery.py). Se ejecutaron R y make config lint test en los proyectos forma-ci-da2b343889e5 y forma-ci-b0bae1a5ca32. Ambos resultados finales fueron satisfactorios. Los identificadores de tareas se abrevian.

| ID | Comando o prueba | Esperado | Resultado observado | Estado |
|---|---|---|---|---|
| BE-01 | manage.py check y health ready | PostgreSQL y esquema accesibles | Sin errores, ready OK. El mismo control rechazó antes de migrar | Superada |
| BE-02 | Regeneración inferior, pip check | Bloqueos idénticos y compatibles | cmp sin diferencias en ambos archivos, sin requisitos rotos | Superada |
| BE-03 | T migrate, migrate accounts zero, migrate | Aplicar, revertir y reaplicar | 15 migraciones iniciales, accounts.0001 revertida y restaurada. Sin cambios pendientes | Superada |
| BE-04 | T test_product_roles | Identificador correcto | UUID v4, email, sin username, timestamps ordenados | Superada |
| BE-05 | T test_database_constraints | Rechazar duplicado por capitalización | UPDATE directo produjo IntegrityError | Superada |
| BE-06 | T test_product_roles y test_database_constraints | Tres opciones válidas | Las tres aceptadas, OTHER rechazado en BD | Superada |
| BE-07 | docker compose top y ps | Procesos reales sin root | Gunicorn y procesos Celery UID 10001 saludables | Superada |
| BE-08 | R publicación desde manage.py shell | Entrega con mismo identificador | 45af6bff consumida por worker y evidencia en caché | Superada |
| BE-09 | R y test_scheduler_exclusion | Programación persistente y exclusiva | 17e71da4 ejecutada por calendario, contador recuperado al recrear Beat, segundo bloqueo rechazado | Superada |
| BE-10 | R reinicios e interrupción SQL | Recuperar y reintentar | 62be182f enviada con worker parado, 79970397 tras reiniciar Redis sin reemplazar worker, fa717ad4 completada tras un reintento SQL | Superada |
| BE-11 | T pytest, Ruff, Black, mypy | ≥85 % y calidad sin fallos | 19 pruebas, 87,02 %, 24 archivos en mypy sin incidencias, Ruff y Black correctos | Superada |
| BE-12 | git diff --check y auditoría documental | Guías y decisiones | ADR 0011–0014, registro de evidencias y comandos | Superada |
| BE-13 | T test_permissions y CRUD de usuarios | Privilegios limitados, extensión y permisos futuros | Sin DDL, TEMP, SET ROLE ni escritura sobre django_migrations. DML y secuencia disponibles. pg_trgm 1.6 | Superada |
| BE-14 | T env -u DJANGO_SECRET_KEY y check --deploy --fail-level WARNING | Denegar sin clave, configuración estricta válida | Error esperado sin clave, cero avisos en dominio sintético con preload | Superada |
| BE-15 | T test_business_day | Calendario de Bogotá | UTC, medianoche, cambio de mes, año y día bisiesto correctos. Instante ingenuo rechazado | Superada |
| BE-16 | T test_internal_admin_is_explicit | Sin promoción implícita | Los tres roles sin flags administrativos, alta interna explícita con Argon2 | Superada |
| BE-17 | T y R | Repetibilidad | Dos proyectos desde cero, 19/19 en ambos | Superada |
| BE-18 | T seed_demo en producción y dos ejecuciones locales | Denegar en producción y conservar datos | CommandError esperado, cero cambios locales y cero usuarios | Superada |

Cobertura de sentencias de apps y config, incluidos settings, WSGI, comandos, tareas y scheduler. 208 sentencias, 27 sin ejecutar bajo pytest. Solo se excluyen migraciones generadas, probadas por separado. manage.py es lanzador, los scripts de operaciones y las propias pruebas quedan fuera del paquete medido. Servicios de calendario y modelo de usuarios al 100 %. Aún no existen servicios críticos BR. Las pruebas de procesos externos no incrementan la cifra.

### Incidencias corregidas y límites

La primera suite detectó tres fallos al validar un correo con espacios antes de normalizarlo. Se normaliza al inicio de clean_fields. La primera generación de migraciones advirtió que el rol aún no estaba aprovisionado. Se repitió la comprobación con base migrada. Se corrigió la captura del contador de Beat, que aparecía en varias líneas. El caso sin clave elimina la variable dentro del contenedor para evitar heredar valores. La política host de HSTS conserva dos avisos de despliegue documentados en [SECURITY](SECURITY.md). No hay despliegue real. El usuario de la imagen de herramientas no puede sobrescribir los bloqueos de /tmp, por eso se comparan en un subdirectorio nuevo.

### Regresión de F0b

Se resolvieron los tres modelos Compose, se comprobaron los seis servicios saludables, el montaje original forma_postgres_data de 2026-12-27T21:22:04Z y la repetición de provision y migrate sin perder el volumen. Las imágenes suman 34 capas verificadas (11, 7, 7 y 9), Nginx válido, dos entregas SMTP y frontend sin DNS ni TCP directo a datos. La prueba de persistencia de F0b se realizó en una base desechable. Las interrupciones deliberadas de PostgreSQL y Redis se limitaron a pruebas. Consultar [F0b](F0B.md) para la línea base. No se revisaron recursos externos.

## Dependencias y mantenimiento

Python 3.12.16 linux/amd64. Django 5.2.20, DRF 3.18.3, drf-spectacular 0.30.0, psycopg 3.3.11, Celery 5.7.0, cliente Redis 8.2.1, Gunicorn 27.0.1, argon2-cffi 25.1.0. Bloqueos con hashes de [ejecución](../backend/requirements/runtime.txt) y [desarrollo](../backend/requirements/dev.txt). El segundo está restringido por el primero. Herramientas verificadas con pip-tools 7.7.0, pytest 9.2.0, pytest-django 4.14.0, pytest-cov 7.1.0, Ruff 0.17.8, Black 26.12.0 y mypy 2.5.0. DRF y drf-spectacular se instalan sin publicar rutas.

Para verificar con el entorno bloqueado, construir la etapa tools y resolver copias temporales:

```powershell
docker build -f Dockerfile.backend --target tools -t forma-tools:f0c .
docker run --rm -v "${PWD}/backend/requirements:/req:ro" forma-tools:f0c sh -ec 'mkdir /tmp/locks; cp /req/* /tmp/locks/; cd /tmp/locks; for f in runtime dev; do pip-compile --quiet --generate-hashes --allow-unsafe --no-emit-index-url --no-header --strip-extras --output-file=$f.txt $f.in; cmp /req/$f.txt $f.txt; done; pip check'
```

Para actualizar intencionadamente editar los archivos .in y ejecutar lo siguiente con red autorizada. Revisar el diff, reconstruir imágenes y repetir T y R. El build usa --require-hashes para ambos entornos.

```powershell
docker run --rm -v "${PWD}/backend/requirements:/req" -w /req forma-tools:f0c sh -ec 'for f in runtime dev; do pip-compile --upgrade --generate-hashes --allow-unsafe --no-emit-index-url --no-header --strip-extras --output-file=$f.txt $f.in; done'
```

## Datos y credenciales

El operador conserva la contraseña de inicialización de F0b. credentials.py añade solo secretos ausentes. provision usa el administrador local a través del socket del contenedor. Repetirlo restablece las credenciales de los dos roles al valor configurado, sin eliminar filas. No usar en una instancia compartida. Mantener una copia de seguridad y controlar el acceso al daemon.

| Rol | Privilegios |
|---|---|
| Inicial del volumen, equivalente a forma_admin | Inicialización, roles, esquema y extensión. No se inyecta en los servicios de aplicación |
| forma_migrator | CONNECT, propietario de forma y sus objetos, DDL dentro de ese esquema. Sin superusuario, creación de roles o bases |
| forma_app | CONNECT, USAGE de esquema y secuencias, SELECT de secuencias, CRUD de tablas actuales y futuras del migrador. Solo lectura sobre django_migrations tras migrate |

El comando migrate no se ejecuta durante el arranque. Un cambio de credenciales exige coordinación explícita. No copiar config expandido a un informe. El rol de migración no se entrega a procesos persistentes.

## Limpieza

El ejecutor elige un nombre forma-ci aleatorio, rechaza recursos ya existentes y utiliza down --volumes únicamente para ese proyecto en finally. Si se interrumpe, recuperar el nombre exacto impreso, inspeccionar docker compose -p NOMBRE -f docker-compose.yml -f docker-compose.test.yml ps -a y verificar etiquetas y volúmenes del proyecto desechable antes de usar ese mismo prefijo con down --volumes. Nunca usar esa opción sobre forma, forma-prod o recursos ajenos. No ejecutar limpiezas globales.
