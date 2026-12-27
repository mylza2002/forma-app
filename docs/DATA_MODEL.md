# Modelo conceptual

Sin migraciones en F0a. Entidades previstas con UUID y marcas de creación y actualización.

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
