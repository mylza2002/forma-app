# Instrucciones de trabajo

Al iniciar cada sesión lee README.md, CONTRIBUTING.md, CHANGELOG.md, docs/*.md y todos los ADR en docs/adr/. Comprueba rama, cambios locales y autorización en PROJECT_STATUS. Nunca publiques docs/references/ ni sus archivos. Si faltan fuentes locales, solicita las necesarias. Revisa la especificación de docs/references, el HTML navegable y las anotaciones del PDF relevantes. El contrato técnico define arquitectura y fases. El prototipo define interfaz y comportamiento. Ante contradicciones registra la duda en OPEN_QUESTIONS y consulta antes de decidir.

Trabaja en chore/phase-0-foundations durante F0. Sigue CONTRIBUTING.md. Nunca trabajes en main salvo inicialización. No fusiones, borres ramas, fuerces pushes ni realices operaciones destructivas sin autorización. Detente tras cada subfase hasta aprobación expresa. F1 requiere cierre formal de F0. Antes de Docker espera los archivos de finanzas y entrega la comparación de reutilización, adaptación y descarte.

Orden obligatorio por dominio y fase: modelos y services, pruebas, API, interfaz. Toda regla vive en services. Vistas delgadas. Cada BR exige prueba que cite su ID y enlace real en BUSINESS_RULES. Mantén SCREEN_MAP, estado, documentación de sección 12 y ADR al día. Ningún cambio de arquitectura o stack sin ADR. Sigue SECURITY y TESTING. Conserva desplegables, paginación y diseño propio. Nunca persistas ni muestres la categoría prohibida por BR-14. Solo Con horario o Sin horario. Series confirmadas inmutables. Sustituye datos SIMULADOS por cálculos reales.

Entrega cambios, archivos, ADR, comandos, pruebas, lint, build, cobertura, migraciones, OpenAPI, rama, commits, PR, riesgos, verificación personal y propuesta siguiente. Distingue planes de resultados ejecutados.
