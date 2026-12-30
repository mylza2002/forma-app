# Verificación

Desde la raíz en PowerShell, con el manifiesto privado local:

```powershell
git status --short --branch
git diff --check main...HEAD
git log --all -- docs/references
git check-ignore docs/references/SHA256SUMS
Get-Content docs/references/SHA256SUMS -Encoding UTF8 | ForEach-Object {
  $hash,$name = $_ -split '  ',2
  if ((Get-FileHash -Algorithm SHA256 -LiteralPath "docs/references/$name").Hash -ne $hash) { throw $name }
}
(Select-String -Path docs/BUSINESS_RULES.md -Pattern '^\| BR-').Count
(Select-String -Path docs/SCREEN_MAP.md -Pattern '^\| \d+ ').Count
```

Esperar solo los tres originales versionados, exclusión activa del manifiesto, hashes sin errores, 33 reglas y 48 pantallas. Una clonación pública carece del manifiesto privado.

[F0d](F0D.md) incorpora recuperación HTTP y verificación del contrato con `python tools/api/contract.py`.

F0c utiliza pytest, pytest-django y PostgreSQL real, nunca SQLite. Ver [ejecución](F0C.md). Incorporar factory_boy al necesitar fábricas de dominio. Cobertura global backend ≥85 % y servicios críticos 100 %. Hypothesis para movimientos, aislamiento por rol, inmutabilidad y migraciones reversibles. Desde F0e Vitest y Testing Library con objetivo inicial 85 % funcional. Playwright para flujos críticos y k6 para carga. Sin pruebas artificiales ni umbrales reducidos.

## Frontend

Ver [WEB-01…07](F0E.md). Vitest y Testing Library miden líneas, funciones, ramas y sentencias con mínimo 85 % por métrica. Incluyen el código funcional de src. Se excluyen declaraciones sin ejecución y el montaje main.tsx, que se ejercita en Chromium. Playwright comprueba Vite y Nginx mediante el proxy real. La prueba de PWA requiere Nginx porque solo el build registra el worker.

## F0f

Las comprobaciones [SEC-01…09](F0F.md) combinan pytest con CSRF real, eventos sintéticos, navegador, análisis local de imágenes y una sonda de correlación con un marcador aleatorio. Ejecutar make security con desarrollo activo. No sustituye las suites de regresión.

## Regresión de fase 0

Ejecutar desde la raíz los comandos de [F0g](F0G.md). Las condiciones de cada trabajo se conservan en [Actions](../.github/workflows/forma.yml). Usar la ejecución de la revisión examinada. Un éxito anterior no sustituye una comprobación fallida en esa revisión.
