# FORMA

FORMA será una PWA de entrenamiento personalizado para superadmin, entrenador y cliente. F0c incluye infraestructura, backend técnico y pruebas. Los tres originales se versionan sin cambios en [docs/references](docs/references/). El manifiesto local queda fuera de Git.

## Desarrollo en PowerShell

Desde la raíz, con Docker Desktop en modo Linux y Python 3 disponible para las comprobaciones, ejecutar en una instalación nueva:

```powershell
./docker/scripts/init-local.ps1
python docker/scripts/credentials.py
./docker/scripts/check-ports.ps1
python docker/scripts/check-config.py
docker compose up -d --wait db redis mailpit
docker compose build backend
python docker/scripts/database.py provision
python docker/scripts/database.py migrate
docker compose up -d --wait
docker compose exec -T backend python manage.py health ready
docker compose exec -T backend python manage.py seed_demo
docker compose ps
```

Si ya existe .env, conservarlo. Comprobar puertos solo antes de levantar servicios. Abrir [Mailpit](http://127.0.0.1:8026) con el puerto predeterminado. Para detener sin perder volúmenes usar `docker compose down`. Consultar [operación](docs/OPERATIONS.md) y [evidencia INF](docs/F0B.md).

Para actualizar desde F0b, omitir init-local.ps1, conservar .env y ejecutar credentials.py una vez. Este paso añade las tres claves ausentes. Conservar el volumen existente. Los arranques siguientes solo requieren docker compose up -d --wait. El perfil apps reserva el frontend. Sin endpoints ni interfaz hasta las subfases correspondientes. Ver [pruebas y estado de F0c](docs/F0C.md). La medición integral corresponde a F0g.

- [Estado y plan](docs/PROJECT_STATUS.md)
- [Arquitectura](docs/ARCHITECTURE.md) y [modelo](docs/DATA_MODEL.md)
- [Reglas](docs/BUSINESS_RULES.md), [pantallas](docs/SCREEN_MAP.md) y [preguntas](docs/OPEN_QUESTIONS.md)
- [API](docs/API.md), [interfaz](docs/FRONTEND.md) y [notificaciones](docs/NOTIFICATIONS.md)
- [Seguridad](docs/SECURITY.md), [operación](docs/OPERATIONS.md) y [verificación](docs/TESTING.md)
- [Contribución](CONTRIBUTING.md) y [cambios](CHANGELOG.md)

La clonación incluye el prototipo. Si dispones del manifiesto local, consulta [cómo comprobar su integridad](docs/TESTING.md). Los accesos de demostración y la fecha fija solo pertenecen al prototipo.
