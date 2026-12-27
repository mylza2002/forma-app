# Arquitectura objetivo y base Docker de F0b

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

## Topología efectiva de desarrollo

| Red | Miembros del modelo completo | Servicios permanentes en F0b |
|---|---|---|
| app | frontend, backend, worker, beat | Ninguno |
| data interna | db, redis, backend, worker, beat | db, redis |
| mail | mailpit, backend, worker | mailpit |

El frontend solo comparte app. Los procesos Python pueden usar app para salida futura a correo externo, push y observabilidad, sujetos a la política del proveedor. La red mail solo se crea en desarrollo. El proxy Nginx conserva /api/ y usa DNS Docker. La entrada de producción estará detrás de un terminador TLS confiable. Vite implementará la misma ruta en F0e.

Consultar ADR [Compose](adr/0005-docker-compose.md), [redes](adr/0006-aislamiento.md), [proxy](adr/0007-proxy-mismo-origen.md), [imágenes](adr/0008-builds-reproducibles.md), [salud](adr/0009-healthchecks.md) y [Redis](adr/0010-redis.md).
