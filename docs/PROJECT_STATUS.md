# Estado · F0a en revisión

Autorizada exclusivamente F0a. Repositorio público mylza2002/forma-app, main protegida, rama chore/phase-0-foundations. Originales y manifiesto locales excluidos de Git. ADR 0001–0004 aceptados como diseño. Sin implementación de BR, migraciones, API ni CI. Ver [decisiones pendientes](OPEN_QUESTIONS.md).

| Subfase y commit previsto | Alcance | Aceptación y pruebas | Documentación |
|---|---|---|---|
| F0a · docs/chore | Repositorio y convenciones | Revisar hashes privados, exclusión, enlaces, 33 BR, 48 vistas, PR borrador | Estado, ADR y matrices |
| F0b · chore(docker) | Docker y ambientes | Validar Compose, aislamiento, red y salud de servicios disponibles | OPERATIONS |
| F0c · feat(core) | Usuario y servicios | Migrar y revertir, probar unicidad en PostgreSQL y tareas reales | DATA_MODEL, TESTING |
| F0d · feat(api) | REST y tipos | Validar esquema, documentación y generación TS | API |
| F0e · feat(web) | React y PWA | Compilar, probar renderizado, accesibilidad y caché | FRONTEND |
| F0f · chore(security) | Seguridad y observabilidad | Verificar redacción de datos y configuración por ambiente | SECURITY |
| F0g · ci | Integración y cierre | CI verde, siete servicios saludables, instalación medida, OpenAPI y cobertura | TESTING, OPERATIONS y cierre |

Próximo paso autorizado tras entrega: esperar revisión. F0b bloqueada hasta aprobación expresa y entrega de configuración de finanzas para comparar antes de copiar, o autorización posterior de diseño independiente. Cada fila requiere aprobación separada. F1 exige cierre formal de F0.
