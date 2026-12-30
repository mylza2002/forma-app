# Contribuir

Usa una rama por fase o funcionalidad desde main y commits pequeños en español con prefijos chore:, docs:, feat:, fix:, test: o ci:. Para F0 usa chore/phase-0-foundations. Abre PR en borrador hacia main y actualiza alcance, evidencia y pendientes en cada entrega. La autorización de una subfase no autoriza la siguiente ni el merge.

Revisa git status, git diff --cached y los archivos nuevos antes de publicar. Este repositorio es público. Excluye credenciales, datos reales, volcados y configuraciones privadas. En docs/references/ solo se permiten la especificación, el prototipo y el PDF originales. Mantén el manifiesto local fuera de Git. Usa UTF-8 y LF para nuevos textos. Documenta decisiones no triviales en docs/adr/ con contexto, decisión, consecuencias y estado.

Fija versiones exactas compatibles y archivos de bloqueo. Desde las subfases correspondientes usa pre-commit, Ruff, Black, mypy, ESLint y Prettier. No omitas fallos ni bajes umbrales. Sigue [verificación](docs/TESTING.md).

## Publicación de cambios

En cada clon instalar Git, Python 3 disponible como python y Gitleaks 8.30.1 verificado desde [su distribución](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1) en PATH. En Windows también se admite .git/forma-tools/gitleaks.exe. Verificar primero si existe una política local de hooks y conservarla. Desde la raíz:

```powershell
git config --get core.hooksPath
git config --local core.hooksPath .githooks
python tools/ci/test_publication.py
python tools/ci/publication.py
```

pre-commit valida el índice y pre-push inspecciona las revisiones alcanzables de cada rama o etiqueta enviada, incluso archivos borrados posteriormente. Se exigen los tres blobs autorizados en la punta y se rechazan copias, sustituciones, manifiestos y patrones sensibles. La huella adicional del manifiesto solo se calcula cuando está presente en local. Un clon nuevo sigue validando rutas, contenido característico y blobs. No copiar el manifiesto al servidor. Los hooks se pueden omitir o alterar y los detectores pueden no reconocer secretos transformados. Revisar el diff antes de publicar. Ante coincidencias, corregir el origen sin divulgar el contenido ni reescribir el historial sin autorización.
