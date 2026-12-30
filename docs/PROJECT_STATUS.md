# Estado · F0a–F0e cerradas, F0f aprobada con SEC-08 pendiente, F0g en curso

Repositorio público mylza2002/forma-app, main protegida, rama chore/phase-0-foundations y PR #1 en borrador. Por autorización posterior se versionan los tres originales de docs/references/ sin cambios. Solo el manifiesto permanece privado. Continúan pendientes 33 BR, 48 pantallas, API de negocio y validación final de CI. Ver [decisiones pendientes](OPEN_QUESTIONS.md).

| Subfase y commit previsto | Alcance | Aceptación y pruebas | Documentación |
|---|---|---|---|
| F0a · docs/chore | Repositorio y convenciones | Revisar hashes privados, exclusión, enlaces, 33 BR, 48 vistas, PR borrador | Estado, ADR y matrices |
| F0b · chore(docker) | Docker y ambientes | Validar Compose, aislamiento, red y salud de servicios disponibles | OPERATIONS |
| F0c · feat(core) | Usuario y servicios | Migrar y revertir, probar unicidad en PostgreSQL y tareas reales | DATA_MODEL, TESTING |
| F0d · feat(api) | REST y tipos | Validar esquema, documentación y generación TS | API |
| F0e · feat(web) | React y PWA | Compilar, probar renderizado, accesibilidad y caché | FRONTEND |
| F0f · chore(security) | Seguridad y observabilidad | Verificar redacción de datos y configuración por ambiente | SECURITY |
| F0g · ci | Integración y cierre | [Bloqueo automatizado previo al push](SECURITY.md) de referencias privadas, secretos y archivos sensibles, CI verde, siete servicios saludables, instalación inferior a 15 min, OpenAPI y cobertura | TESTING, OPERATIONS y cierre |

F0b cerrada por aprobación expresa. Se conserva la [evidencia original](F0B.md). Durante F0b cambió el identificador del contenedor auxiliar de auditoría de finanzas. Causa desconocida. No se investigaron recursos ajenos en F0c.

F0c ejecutada con seis servicios saludables, usuario mínimo, roles de base de datos, migración, 19 pruebas y 87,02 % de cobertura. Consultar [BE-01…18](F0C.md) y ADR 0011–0014. Cierre aprobado.

[F0d](F0D.md) implementada con 35 pruebas y cobertura del 91,52 %. Cierre aprobado tras verificar API-13…20. [F0e](F0E.md) ejecutada con siete servicios saludables, ocho pruebas unitarias web y cinco ejecuciones Playwright. Sin pantallas funcionales nuevas. Cierre aprobado. [F0f](F0F.md) implementada. 38 pruebas backend, 10 Vitest y 6 Playwright aprobadas. Siete servicios saludables. Pendientes hallazgos de imágenes y Workbox, dominio y HSTS. F0f aprobada con SEC-08 pendiente. [F0g](F0G.md) autorizada. Bloquean el cierre la auditoría de imágenes y la validación de CI. F1 exige cierre formal de F0.

[F0g.1](F0G1.md) autorizada para validación y remediación. SEC-08, CI-01 y CI-05 bloqueados. Sin cierre, merge, aceptación de riesgos ni F1. Candidatos probados exclusivamente en volúmenes desechables.

## Punto de reanudación · F0g

Última intervención autorizada dentro de F0g. Consultar [cierre](F0G.md), [VEX y vigencia](SECURITY.md) y el estado del [PR 1](https://github.com/mylza2002/forma-app/pull/1) para la punta de la rama. Si la ejecución está incompleta verificar primero su resultado. No repetir extensiones. Pendiente decisión conjunta sobre riesgo temporal de desarrollo, cierre condicionado, merge e inicio de F1. Sin aprobación explícita no activar la variable, fusionar ni empezar funciones. Producción bloqueada.
