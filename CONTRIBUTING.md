# Contribuir

Usa una rama por fase o funcionalidad desde main y commits pequeños en español con prefijos chore:, docs:, feat:, fix:, test: o ci:. Para F0 usa chore/phase-0-foundations. Abre PR en borrador hacia main y actualiza alcance, evidencia y pendientes en cada entrega. La autorización de una subfase no autoriza la siguiente ni el merge.

Revisa git status, git diff --cached y los archivos nuevos antes de publicar. Este repositorio es público. Excluye credenciales, datos reales, volcados y configuraciones privadas. En docs/references/ solo se permiten la especificación, el prototipo y el PDF originales. Mantén el manifiesto local fuera de Git. Usa UTF-8 y LF para nuevos textos. Documenta decisiones no triviales en docs/adr/ con contexto, decisión, consecuencias y estado.

Fija versiones exactas compatibles y archivos de bloqueo. Desde las subfases correspondientes usa pre-commit, Ruff, Black, mypy, ESLint y Prettier. No omitas fallos ni bajes umbrales. Sigue [verificación](docs/TESTING.md).
