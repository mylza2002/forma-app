# Estado · F0a aprobada con ajustes de cierre

Repositorio público mylza2002/forma-app, main protegida, rama chore/phase-0-foundations y PR #1 en borrador. Verificados tres SHA-256 locales, exclusión del manifiesto y originales en el historial público accesible de ambas ramas y referencias del PR, sin etiquetas. Matriz de 33 reglas y 48 pantallas comprobada. ADR 0001–0004 aceptados como diseño. Sin implementación de BR, migraciones, API ni CI. Ver [decisiones pendientes](OPEN_QUESTIONS.md).

| Subfase y commit previsto | Alcance | Aceptación y pruebas | Documentación |
|---|---|---|---|
| F0a · docs/chore | Repositorio y convenciones | Revisar hashes privados, exclusión, enlaces, 33 BR, 48 vistas, PR borrador | Estado, ADR y matrices |
| F0b · chore(docker) | Docker y ambientes | Validar Compose, aislamiento, red y salud de servicios disponibles | OPERATIONS |
| F0c · feat(core) | Usuario y servicios | Migrar y revertir, probar unicidad en PostgreSQL y tareas reales | DATA_MODEL, TESTING |
| F0d · feat(api) | REST y tipos | Validar esquema, documentación y generación TS | API |
| F0e · feat(web) | React y PWA | Compilar, probar renderizado, accesibilidad y caché | FRONTEND |
| F0f · chore(security) | Seguridad y observabilidad | Verificar redacción de datos y configuración por ambiente | SECURITY |
| F0g · ci | Integración y cierre | [Bloqueo automatizado previo al push](SECURITY.md) de referencias privadas, secretos y archivos sensibles, CI verde, siete servicios saludables, instalación inferior a 15 min, OpenAPI y cobertura | TESTING, OPERATIONS y cierre |

Configuración técnica externa revisada en modo lectura para la comparación solicitada. Autorizada solo la preparación del diseño de F0b. Esperar aprobación expresa antes de implementar Docker. Las comprobaciones de aplicaciones se reparten entre F0c, F0d y F0e. Verificación integral en F0g. Cada fila requiere aprobación separada. F1 exige cierre formal de F0.
