# Arquitectura prevista · F0a

Contexto, contenedores y componentes del monolito según ADR 0001.

```mermaid
flowchart LR
  Roles[Superadmin, entrenador y cliente] --> PWA
  subgraph FORMA
    PWA[React PWA] --> API
    subgraph API[Django REST]
      V[Vistas y permisos] --> S[Servicios] --> M[Modelos]
    end
    M --> DB[(PostgreSQL)]
    S --> R[(Redis)]
    Beat --> R --> Worker --> DB
  end
  Worker --> Correo
```

Réplicas web sin estado local, trabajos idempotentes, consultas paginadas e índices por vínculo y fecha. Medir p95 de lectura inferior a 300 ms y escritura inferior a 600 ms con 10 000 clientes en F8.
