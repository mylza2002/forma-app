# Operación prevista

F0b requiere autorización y comparación previa de los archivos de finanzas. Aislar nombres, red, puertos, volúmenes y variables. Documentar desarrollo, pruebas y producción. Verificar coexistencia sin modificar finanzas. Sentry opcional y sin cuenta local requerida.

Medir instalación limpia desde la preparación de .env hasta comprobación funcional, incluyendo construcción, arranque, migración y semilla explícitas. Objetivo inferior a 15 minutos. Distinguir proceso vivo, dependencias disponibles y funcionalidad tras migrar. En F0b validar solo lo ejecutable. Repetir integralmente en F0g.

| Make futuro | PowerShell previsto |
|---|---|
| make up | docker compose up -d --build |
| make down | docker compose down |
| make logs | docker compose logs -f |
| make migrate | docker compose exec backend python manage.py migrate |
| make seed | docker compose exec backend python manage.py seed_demo |
| make shell | docker compose exec backend python manage.py shell |

Definir equivalencias de test y lint con las suites reales. Pendientes despliegue portable, alertas, respuesta a incidentes y ensayo de restauración de copias diarias cifradas antes del cierre de F8.
