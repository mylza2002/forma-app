# Arquitectura objetivo y procesos de F0e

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

| Red | Miembros del modelo completo | Servicios permanentes en F0e |
|---|---|---|
| app | frontend, backend, worker, beat | frontend, backend, worker, beat |
| data interna | db, redis, backend, worker, beat | db, redis, backend, worker, beat |
| mail | mailpit, backend, worker | mailpit, backend, worker |

El frontend solo comparte app. Los procesos Python pueden usar app para salida futura a correo externo, push y observabilidad, sujetos a la política del proveedor. La red mail solo se crea en desarrollo. El proxy Nginx conserva /api/ y usa DNS Docker. La entrada de producción estará detrás de un terminador TLS confiable. Vite conserva el mismo origen mediante /api/ en 5175.

Consultar ADR [Compose](adr/0005-docker-compose.md), [redes](adr/0006-aislamiento.md), [proxy](adr/0007-proxy-mismo-origen.md), [imágenes](adr/0008-builds-reproducibles.md), [salud](adr/0009-healthchecks.md) y [Redis](adr/0010-redis.md).

## Backend F0c

Solo existen apps.accounts y apps.core. La primera gestiona identidad técnica y la segunda reloj, comandos y sonda asíncrona. Las futuras apps coaches, clients, library, routines, schedule, workouts, postponements, progress, nutrition, billing, notifications y audit se crearán con sus dominios.

Los modelos declaran restricciones persistentes. Los managers resuelven construcción y normalización de usuarios. Los servicios concentran reglas, validan entradas y coordinan escrituras con transaction.atomic. Distinguir ValidationError de IntegrityError y capturar la segunda fuera del bloque atómico. Definir excepciones de dominio cuando exista un caso concreto. No usar señales para reglas. Publicar tareas después del commit, aplicar idempotencia y probar restricciones directamente en PostgreSQL. Ver [decisiones de procesos](adr/0013-procesos.md).

## Seguridad y observabilidad

[Defensa por origen](adr/0021-defensa.md) y [telemetría](adr/0022-telemetria.md). El exportador privado vive en el proceso WSGI. No se añaden servicios a Compose.
