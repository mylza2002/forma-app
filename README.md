# FORMA

FORMA será una PWA de entrenamiento personalizado para superadmin, entrenador y cliente. Este repositorio público contiene la infraestructura de F0b y documentación. Los tres originales y su manifiesto SHA-256 permanecen exclusivamente en el equipo local, fuera de Git.

## Desarrollo en PowerShell

Desde la raíz, con Docker Desktop en modo Linux y Python 3 disponible para las comprobaciones, ejecutar en una instalación nueva:

```powershell
./docker/scripts/init-local.ps1
./docker/scripts/check-ports.ps1
python docker/scripts/check-config.py
docker compose up -d --wait db redis mailpit
docker compose ps
```

Si ya existe .env, conservarlo. Comprobar puertos solo antes de levantar servicios. Abrir [Mailpit](http://127.0.0.1:8026) con el puerto predeterminado. Para detener sin perder volúmenes usar `docker compose down`. Consultar [operación](docs/OPERATIONS.md) y [evidencia INF](docs/F0B.md).

El perfil apps reserva las definiciones futuras. No activarlo para arrancar aplicaciones en esta entrega. No hay interfaz ni endpoints. La medición integral de instalación corresponde a F0g.

- [Estado y plan](docs/PROJECT_STATUS.md)
- [Arquitectura](docs/ARCHITECTURE.md) y [modelo](docs/DATA_MODEL.md)
- [Reglas](docs/BUSINESS_RULES.md), [pantallas](docs/SCREEN_MAP.md) y [preguntas](docs/OPEN_QUESTIONS.md)
- [API](docs/API.md), [interfaz](docs/FRONTEND.md) y [notificaciones](docs/NOTIFICATIONS.md)
- [Seguridad](docs/SECURITY.md), [operación](docs/OPERATIONS.md) y [verificación](docs/TESTING.md)
- [Contribución](CONTRIBUTING.md) y [cambios](CHANGELOG.md)

Una clonación pública no incluye el prototipo. Si dispones de las fuentes locales en `docs/references/`, consulta [cómo comprobar su integridad](docs/TESTING.md). Los accesos de demostración y la fecha fija solo pertenecen al prototipo.
