# Modelo conceptual

## Identidad implementada

accounts.User corresponde a forma.accounts_user. UUID v4, email obligatorio con unicidad exacta y por Lower(email), restricción no vacío y sin espacios exteriores, role de hasta diez caracteres limitado a SUPERADMIN, TRAINER o CLIENT. created_at y updated_at son instantes conscientes. Django gestiona password, last_login, is_active, is_staff, is_superuser, grupos y permisos. Las dos banderas administrativas son falsas por defecto. Un rol funcional nunca las activa por sí mismo.

accounts.0001_initial depende de auth.0012 y configura el modelo intercambiable desde el inicio. Ver [ADR 0012](adr/0012-roles-y-tiempo.md). Los permisos de los objetos futuros dependen del rol que ejecute las migraciones. Ver [ADR 0011](adr/0011-postgresql.md).

F0c incluye accounts.0001_initial. El diagrama de negocio sigue siendo conceptual. Entidades previstas con UUID y marcas de creación y actualización.

```mermaid
erDiagram
  TrainerProfile ||--o{ Coaching : atiende
  ClientProfile ||--o{ Coaching : conserva
  Coaching ||--o{ WorkoutSession : programa
  WorkoutSession ||--o{ SetLog : registra
  Coaching ||--o{ Assessment : mide
  Assessment ||--|{ AssessmentValue : contiene
  MeasurementType ||--o{ AssessmentValue : define
```

Coaching conserva cada historial y admite un único vínculo activo por cliente. Indexar vínculo y fecha de sesión. SetLog único por sesión, ejercicio de rutina y número de serie, sin actualización ni borrado. AssessmentValue único por valoración y tipo. Ver [usuario inicial](adr/0002-usuario.md).
