# FORMA — Especificación técnica para construir el proyecto

> Documento para el agente (o equipo) que implementará FORMA. Léelo completo antes de escribir código.
> **Fuente de verdad del comportamiento:** `forma-prototipo-final.html` (prototipo navegable; las reglas están comentadas en el código con "REGLA:") y `FORMA-prototipo-pantallas-y-anotaciones.pdf` (48 pantallas + anotaciones). Si este documento y el prototipo difieren, consulta al responsable del producto; no improvises.

---

## 1. Qué es FORMA

Plataforma web (PWA, con potencial de app móvil) de **entrenamiento personalizado** con tres roles:

- **Superadmin**: crea y gestiona entrenadores; asigna y reasigna clientes; administra la biblioteca de ejercicios; ve todo en modo informativo.
- **Entrenador**: administra solo a sus clientes (rutinas, horarios, nutrición, pagos, valoraciones); aprueba aplazamientos; agenda diaria y semanal.
- **Cliente**: ve su plan; registra entrenamientos (solo el día actual), valoraciones y, si no tiene horario asignado, la hora real en que entrenó; solicita aplazar o cancela.

Idioma de la interfaz: español (es-CO). Zona horaria de negocio: `America/Bogota`. Moneda: COP.

---

## 2. Recomendación de tecnología

### 2.1 Decisión

| Capa | Elección | Por qué |
|---|---|---|
| Backend | **Python 3.12 + Django 5 + Django REST Framework** | Modelo relacional complejo, roles/permisos, migraciones, admin, auth y madurez. Es el camino más estable y productivo para una app de negocio con muchas reglas. |
| Base de datos | **PostgreSQL 16** | Integridad relacional, JSONB, índices parciales, `pg_trgm` (detección de ejercicios duplicados), particionado. |
| Tareas en segundo plano | **Celery + Redis** (beat para programadas) | Vencimientos, notificaciones, expiración de solicitudes, materialización de sesiones. |
| Frontend | **React 18 + TypeScript + Vite + Tailwind CSS** | Interfaz muy interactiva (calendarios, gráficas, modales). SPA que consume la API. |
| PWA | **vite-plugin-pwa (Workbox)** | Instalable, caché, notificaciones push, base para offline. |
| App móvil (futuro) | **Capacitor** empaquetando el mismo frontend | Publicar en tiendas sin reescribir. Alternativa más adelante: React Native reutilizando la API. |
| Datos del cliente en front | **TanStack Query**, React Hook Form + Zod | Caché del servidor, formularios con validación tipada. |
| Gráficas | **Recharts** (barras, líneas) | Suficiente para las gráficas del prototipo. |
| API | **REST `/api/v1`** + **OpenAPI** con `drf-spectacular` | Contrato claro; genera cliente TypeScript (`openapi-typescript`). |
| Infra | **Docker**, GitHub Actions, despliegue en Render / Fly.io / Railway (inicio) o AWS ECS (escala) | Reproducible, barato al inicio, migrable. |
| Observabilidad | **Sentry**, logs JSON, métricas Prometheus (`django-prometheus`) | Estabilidad en producción. |

### 2.2 Django vs FastAPI (respuesta corta)

| Criterio | Django + DRF | FastAPI |
|---|---|---|
| Velocidad de desarrollo en un CRUD con muchas reglas | **Alta** (ORM, migraciones, auth, admin, permisos incluidos) | Media (hay que ensamblar SQLAlchemy, Alembic, auth, admin) |
| Estabilidad / madurez | **Muy alta** | Alta, ecosistema más joven |
| Rendimiento bruto | Suficiente (cuello de botella real = base de datos) | Mayor en I/O asíncrono |
| Documentación automática de API | Con drf-spectacular | Nativa |
| Panel interno de soporte | **Django Admin gratis** | No existe |
| Escalabilidad | Horizontal (web sin estado) | Horizontal |

**Se elige Django.** FastAPI sería preferible solo si el producto fuera una API de muy alta concurrencia con mucho I/O asíncrono o microservicios de IA; no es el caso. La escalabilidad de FORMA depende del diseño de datos, los índices, la paginación y el uso de colas, no del framework.

### 2.3 Por qué SPA + API y no plantillas de Django

El prototipo es muy interactivo y móvil primero; la PWA y una futura app móvil necesitan una **API única** reutilizable. Mantener API y frontend separados evita rehacer el backend al crear la app.

---

## 3. Arquitectura

**Monolito modular** (un solo despliegue, módulos con fronteras claras). No usar microservicios.

```
[PWA React] --HTTPS--> [Nginx/CDN] --> [Django (gunicorn)] --> [PostgreSQL]
                                              |--> [Redis] <--> [Celery workers + beat]
                                              |--> [Almacenamiento S3 compatible] (fotos futuras)
                                              |--> [Email (SMTP/SES)]  [Web Push / FCM]
```

**Apps de Django (una por dominio):**
`accounts` (usuarios, invitaciones, auth), `coaches` (entrenadores, límites, suspensión), `clients` (clientes, vínculos/coaching), `library` (ejercicios, grupos), `routines` (rutinas, días, plantillas), `schedule` (sesiones programadas, agenda), `workouts` (registro: marcar día, series), `postponements` (aplazar, cancelar), `progress` (valoraciones, medidas), `nutrition`, `billing` (pagos, estados), `notifications`, `audit`, `core` (utilidades, permisos base).

**Capas dentro de cada app:** `models.py` (datos) → `services.py` (**toda la lógica de negocio**, funciones puras o transaccionales) → `api/` (serializers, views, permisos, filtros). Las vistas son delgadas; las reglas viven en `services`.

**Escalabilidad (diseñar desde el inicio):**
- Web sin estado (sesión en token) → réplicas horizontales detrás de un balanceador.
- Paginación obligatoria en todas las listas (sin scroll infinito; ver BR-32).
- Índices en toda clave foránea de consulta frecuente y en `(coaching_id, scheduled_date)`.
- `SetLog` crece rápido: índice `(session_id)` y `(exercise_id, logged_at)`; preparar **particionado mensual** cuando supere ~50 M filas.
- Consultas de agenda y gráficas con `select_related/prefetch_related` y agregaciones en base de datos; caché en Redis para resúmenes del panel.
- Trabajos pesados siempre en Celery, con idempotencia.
- Rate limiting (DRF throttling + a nivel proxy).
- Presupuesto: p95 de API < 300 ms en lecturas, < 600 ms en escrituras, a 10.000 clientes activos.

---

## 4. Seguridad y privacidad (datos de salud = sensibles)

- **Autenticación:** JWT con `djangorestframework-simplejwt`: access 15 min, refresh con rotación, en cookie `HttpOnly + Secure + SameSite`. Contraseñas con **Argon2**.
- **Invitaciones:** crear cliente/entrenador envía enlace de un solo uso (token firmado con expiración 72 h) para definir contraseña. No usar contraseñas temporales conocidas por quien crea la cuenta (el prototipo usa un flujo equivalente de "primer ingreso"; implementar con enlace).
- **Autorización (RBAC + objeto):** cada queryset se filtra por rol. Entrenador solo ve clientes con `Coaching` activo suyo. Cliente solo ve lo propio. Pruebas obligatorias de acceso cruzado (IDOR).
- **Consentimiento:** en el primer ingreso, aceptación de términos y tratamiento de datos de salud (Ley 1581 de 2012, Colombia); guardar versión y fecha. Derecho a exportar y eliminar datos.
- **Cuenta suspendida:** el entrenador y sus clientes no pueden iniciar sesión; invalidar refresh tokens.
- **Auditoría:** `AuditLog` inmutable para reasignaciones, aplazamientos, cancelaciones, cambios de pago, suspensiones y marcado de entrenamiento.
- Otros: CORS restringido, CSP, cabeceras de seguridad, validación de entrada, secretos en variables de entorno, copias de seguridad diarias cifradas con restauración probada, cifrado en reposo y en tránsito, dependencias con escaneo (Dependabot, `pip-audit`, `npm audit`).

---

## 5. Modelo de datos

Todos los modelos: `id` UUID, `created_at`, `updated_at`. Claves y restricciones esenciales:

| Entidad | Campos clave | Restricciones |
|---|---|---|
| **User** | email (único), password_hash, role `SUPERADMIN/TRAINER/CLIENT`, is_active, must_change_password, consent_version, consent_at | email único (insensible a mayúsculas) |
| **TrainerProfile** | user (1-1), name, phone, specialty, client_limit (null = sin límite), status `ACTIVE/SUSPENDED` | límite ≥ clientes activos actuales |
| **ClientProfile** | user (1-1), name, phone, birth_date, height_cm, goal, injuries_notes | — |
| **Coaching** (vínculo cliente-entrenador) | client, trainer, started_on, ended_on, status `ACTIVE/ENDED`, effective_start (para contar semanas), days_per_week, default_sets, default_reps, has_assigned_schedule (bool), resumed_from (null) | **un solo ACTIVE por cliente**; todo el historial cuelga de aquí |
| **MuscleGroup** | name | único |
| **Exercise** | name, name_normalized, muscle_group, equipment, measure_type `REPS/SECONDS`, instructions, video_url, created_by, is_base | índice trigram sobre `name_normalized`; único por nombre normalizado |
| **Routine** | coaching, version | una activa por coaching |
| **RoutineDay** | routine, position, name, name_is_auto, weekday (0=lunes, null), start_time, end_time | end_time > start_time; horario solo válido si `has_assigned_schedule` |
| **RoutineExercise** | day, exercise, position, sets, target (reps o segundos), rest_seconds, note | — |
| **Template** | owner (entrenador), kind `ROUTINE/NUTRITION`, name, payload JSONB | — |
| **WorkoutSession** | coaching, routine_day, scheduled_date, status `SCHEDULED/IN_PROGRESS/COMPLETED/MISSED/CANCELLED`, started_by, started_at (marcado irreversible), actual_start_time, actual_end_time (autorreporte), client_comment, cancelled_by, cancelled_at, cancel_reason, moved_from_date | único `(coaching, routine_day, scheduled_date)` |
| **SetLog** | session, routine_exercise, set_number, kg (null), reps_or_seconds, logged_by, logged_at (servidor) | **INMUTABLE**: sin UPDATE ni DELETE (trigger en BD + permisos); único `(session, routine_exercise, set_number)` |
| **Postponement** | session (origen), mode `BLOCK/SINGLE`, shift_days, target_date, new_start, new_end, reason, requested_by, status `PENDING/APPROVED/REJECTED/EXPIRED`, resolved_by, resolved_at, applied_moves JSONB | un PENDING por sesión |
| **MeasurementType** | code, name, unit, is_required, position | peso obligatorio; resto configurable por entrenador |
| **Assessment** | coaching, taken_on, recorded_by | — |
| **AssessmentValue** | assessment, measurement_type, value | único `(assessment, type)` |
| **NutritionPlan** | coaching (1-1), kcal, protein_g, carbs_g, fat_g, recommendations | — |
| **Meal / MealItem** | plan, name, time, position / meal, food_name, quantity_text, position | — |
| **Payment** | coaching, amount, paid_on, period_start, period_end, registered_by, note | estado del servicio se **calcula** por `period_end` |
| **Notification** | recipient, type, title, body, payload JSONB (deep link: coaching_id, tab, date), read_at | índice `(recipient, read_at, created_at)` |
| **PushSubscription** | user, endpoint, keys, device | — |
| **AuditLog** | actor, action, entity, entity_id, before JSONB, after JSONB, ip | solo inserción |

Medidas iniciales (`MeasurementType`): peso (kg, obligatoria), % grasa, cuello, hombros, pecho, cintura, abdomen, cadera, brazo, muslo, pantorrilla (cm).

**Materialización de sesiones:** una tarea programada genera `WorkoutSession` en estado `SCHEDULED` para un horizonte móvil (p. ej. 8 semanas) según el horario base de la rutina. Aplazar/cancelar **modifica esas sesiones**; no se recalcula el calendario "al vuelo".

---

## 6. Reglas de negocio (invariantes; cada una necesita pruebas)

**Cuentas y reasignación**
- **BR-01** Solo el superadmin crea/suspende entrenadores; el entrenador crea sus clientes. Sin autorregistro.
- **BR-02** Un entrenador suspendido no puede iniciar sesión ni recibir clientes; sus clientes pierden acceso; sus datos se conservan; sus clientes sí pueden reasignarse.
- **BR-03** El límite de clientes se respeta al crear y al asignar. No se puede fijar un límite menor a los clientes actuales.
- **BR-04** Reasignar cierra el `Coaching` actual (guardado, nunca borrado). Con un entrenador nuevo: nuevo `Coaching`, semana 1, sin rutina ni progreso.
- **BR-05** Si el cliente vuelve a un entrenador con el que ya estuvo, el superadmin elige **RETOMAR** (reabre ese historial; `effective_start = hoy − (ended_on − started_on)` para continuar el conteo de semanas) o **EMPEZAR DE NUEVO** (nuevo `Coaching`; el anterior queda archivado).
- **BR-06** Notificar al cliente, al nuevo entrenador y al superadmin.

**Biblioteca**
- **BR-07** Todos los ejercicios son visibles para todos los usuarios, sin importar quién los creó.
- **BR-08** El entrenador edita/elimina solo los suyos; el superadmin cualquiera. No existe "duplicar y editar".
- **BR-09** Sin duplicados: normalizar (minúsculas, sin tildes, singular) y buscar por similitud (`pg_trgm`). Igual normalizado = rechazar (también en servidor). Similitud ≥ 0,8 = advertir y mostrar candidatos con acción "Usar este". Reproducir el algoritmo del prototipo (`sim`, `dupMatches`).

**Rutina**
- **BR-10** El nombre del día se autogenera con los grupos musculares **en el orden elegido** ("Día 1 · Espalda y pecho") hasta que el entrenador lo edite; si lo vacía vuelve a ser automático.
- **BR-11** Se pueden agregar y quitar días; no se puede quitar uno con entrenamiento registrado. Los días con nombre automático se renumeran.
- **BR-12** Aplicar una plantilla reemplaza la rutina en edición y no persiste hasta guardar; conserva el horario del cliente.
- **BR-13** Guardar la rutina notifica al cliente.

**Horario**
- **BR-14** El switch `has_assigned_schedule` decide quién fija la hora. **Nunca** se guarda ni se muestra si el cliente es "virtual"; solo "Con horario / Sin horario".
- **BR-15** Con horario asignado: el entrenador define día de la semana + hora inicio y fin (opcional); el cliente lo ve. Sin horario: el cliente registra fecha, inicio y fin de cada entrenamiento y el entrenador lo ve (rutina y agenda, "registrado por el cliente"). Fin > inicio. Apagar el switch conserva los horarios guardados.

**Registro de entrenamiento**
- **BR-16** Solo se registra el entrenamiento del **día actual** (en `America/Bogota`). Semanas anteriores y siguientes son de solo consulta; las anteriores muestran el detalle de cada ejercicio ejecutado.
- **BR-17** Para ver y llenar series hay que **marcar el día** ("Hoy sí entrené" / "Marcar entrenamiento realizado"). Es **irreversible**: guarda quién y cuándo (hora de servidor).
- **BR-18** Cada serie se confirma con kg y repeticiones (o segundos); una vez confirmada **no se edita ni se desmarca** (`SetLog` inmutable). Kg y repeticiones obligatorios salvo medida por tiempo (sin kg).
- **BR-19** Estado del día: `SCHEDULED → IN_PROGRESS → COMPLETED`; un día que termina sin marcar pasa a `MISSED` ("No entrenado") por tarea programada al cierre del día.
- **BR-20** Cliente y entrenador pueden registrar; se guarda quién registró cada serie.

**Aplazar y cancelar**
- **BR-21** Solo se puede aplazar o cancelar una sesión **programada, futura (hoy o después), sin entrenar y no cancelada**. Nunca hacia atrás. Un día entrenado, no entrenado o vencido no se puede aplazar ni cancelar.
- **BR-22** Modo **BLOQUE**: la sesión y las siguientes de la semana se corren *k* días (k = 1; puede empujar a la semana siguiente). Modo **SINGLE**: mover solo esa sesión a otro día (con rutina o libre) y, opcionalmente, otra hora; mismo día con otra hora = "mover entrenamiento". Implementar como servicio puro con pruebas basadas en propiedades.
- **BR-23** Si lo pide el **cliente**: estado `PENDING`; el entrenador aprueba o rechaza. Rechazo o expiración = nada cambia; si el día termina sin entrenar queda `MISSED`. Si lo hace el **entrenador**: se aplica directo y se notifica al cliente.
- **BR-24** Aprobado: la sesión original queda sin rutina pero conserva la marca "día aplazado"; la rutina aparece en la nueva fecha ("Movido desde el X").
- **BR-25** El aplazamiento aplica solo al periodo vigente del plan: al renovar, el calendario vuelve al horario base.
- **BR-26** **Cancelar** no requiere aprobación: la sesión queda "No entrenado" con comentario "cancelado por X, fecha, motivo" visible en el detalle.
- **BR-27** Trazabilidad completa: historial paginado (quién, cuándo, motivo, resolución, movimientos aplicados).

**Progreso, nutrición, pagos**
- **BR-28** Valoración = peso (obligatorio) + medidas opcionales configurables. La valoración inicial se toma al crear al cliente. La registran cliente o entrenador; la otra parte recibe notificación.
- **BR-29** Gráfica por ejercicio: barras de peso y repeticiones por día de entrenamiento; periodos 30 d / 3 m / 6 m / 1 a; cada serie normalizada a su propio máximo; ejercicios por tiempo muestran solo segundos. Se calcula desde `SetLog` reales.
- **BR-30** Nutrición: un plan por cliente, solo lectura para el cliente; aviso "metas orientativas, no sustituyen a un profesional de la salud".
- **BR-31** Pagos: registro manual por el entrenador. Estados calculados: Al día / Vence pronto (≤ 5 días) / Vencido / Sin pago. El cliente solo ve aviso de vencimiento.

**Transversales**
- **BR-32** **Sin scroll infinito**: listas largas paginadas (5–25 por página según contexto) o en contenedores acotados; secciones largas en bloques **desplegables** y su estado abierto/cerrado se recuerda. No quitar los desplegables.
- **BR-33** Todas las acciones críticas generan `AuditLog` y, cuando corresponde, notificación.

---

## 7. API REST (`/api/v1`)

Convenciones: JSON, paginación `?page=&page_size=` con `count/next/previous/results`, filtros y orden por query string, errores `{code, message, fields}`, idempotencia con cabecera `Idempotency-Key` en POST críticos (marcar día, confirmar serie), fechas ISO-8601 y la fecha "de negocio" siempre en `America/Bogota`.

| Grupo | Endpoints principales | Quién |
|---|---|---|
| Auth | `POST /auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/invitations/accept`, `/auth/password/reset`, `/auth/password/change`, `GET /me` | todos |
| Entrenadores | `GET/POST /trainers`, `GET/PATCH /trainers/{id}`, `POST /trainers/{id}/suspend`, `/reactivate`, `GET /trainers/{id}/clients` | superadmin |
| Clientes | `GET/POST /clients`, `GET/PATCH /clients/{id}`, `POST /clients/{id}/reassign` (`{trainer_id, mode: new|resume}`), `POST /clients/{id}/archive`, `GET /clients/{id}/coachings` | superadmin / entrenador |
| Biblioteca | `GET/POST /exercises`, `PATCH/DELETE /exercises/{id}`, `GET /exercises/similar?name=`, `GET/POST /muscle-groups` | todos leen; crea/edita según BR-08 |
| Rutina | `GET/PUT /coachings/{id}/routine` (guarda la rutina completa), `GET/POST/DELETE /templates` | entrenador |
| Agenda | `GET /agenda?from=&to=` (sesiones del entrenador), `GET /coachings/{id}/sessions?from=&to=` | entrenador / cliente |
| Registro | `POST /sessions/{id}/start` (irreversible), `POST /sessions/{id}/sets` (confirmar serie), `PATCH /sessions/{id}/actual-time`, `PATCH /sessions/{id}/comment` | entrenador / cliente (BR-16..20) |
| Aplazar/cancelar | `POST /sessions/{id}/postpone`, `POST /postponements/{id}/approve`, `/reject`, `POST /sessions/{id}/cancel`, `GET /coachings/{id}/postponements` | cliente solicita; entrenador aprueba |
| Progreso | `GET/POST /coachings/{id}/assessments`, `GET /coachings/{id}/charts/exercise?exercise=&period=`, `GET /coachings/{id}/charts/measure?type=` | ambos |
| Nutrición | `GET/PUT /coachings/{id}/nutrition` | entrenador escribe |
| Pagos | `GET/POST /coachings/{id}/payments` | entrenador |
| Panel | `GET /dashboard/superadmin`, `GET /dashboard/trainer` | por rol |
| Notificaciones | `GET /notifications`, `POST /notifications/{id}/read`, `/read-all`, `POST /push/subscribe` | todos |

Publicar el esquema OpenAPI en `/api/schema/` y la documentación interactiva en `/api/docs/`. Generar el cliente TypeScript del frontend a partir del esquema.

---

## 8. Notificaciones

Modelo único con envío por canal (en la app siempre; push y correo según preferencia). Cada notificación lleva `payload` con destino profundo (`coaching_id`, `tab`, `date`) para redirigir.

| Evento | Destinatario |
|---|---|
| Rutina asignada o actualizada | Cliente |
| Horario asignado o cambiado (incluye activar/desactivar) | Cliente |
| Entrenamiento marcado/registrado | La otra parte |
| Comentario del cliente en un día | Entrenador |
| Valoración registrada | La otra parte |
| Pago registrado | Cliente |
| Plan por vencer / pago vencido | Cliente y entrenador |
| Solicitud de aplazamiento | Entrenador |
| Aplazamiento aprobado / rechazado / aplicado por el entrenador | Cliente |
| Cancelación de entrenamiento | La otra parte |
| Cliente reasignado | Cliente, nuevo entrenador, superadmin |
| Cuenta suspendida / reactivada | Entrenador (correo) |

Reglas: crear la notificación dentro de la misma transacción que la acción; envío por canal en Celery; idempotente; pendiente de v2: notificar cambios de nutrición y recordatorios previos al entrenamiento.

---

## 9. Tareas programadas (Celery beat)

1. Materializar sesiones del horizonte móvil.
2. Cierre del día: sesiones no marcadas → `MISSED`; solicitudes pendientes de días pasados → `EXPIRED`.
3. Calcular vencimientos de plan y emitir notificaciones (por vencer / vencido).
4. Limpiar invitaciones y tokens expirados.
5. Respaldo y verificación de salud.

Todas idempotentes y con reintentos con espera exponencial.

---

## 10. Frontend (PWA)

- **Estructura:** `src/app` (rutas, layout, proveedores), `src/features/<dominio>` (componentes + hooks + api por dominio), `src/shared` (UI, utilidades), `src/api` (cliente generado del OpenAPI).
- **Rutas por rol** (guardas de ruta + redirección): `/` login; `/primer-ingreso`; superadmin `/panel`, `/entrenadores`, `/entrenadores/:id`, `/clientes`, `/clientes/:id`, `/biblioteca`; entrenador `/agenda`, `/clientes`, `/clientes/:id/{resumen|rutina|progreso|nutricion|pagos|perfil}`, `/clientes/:id/rutina/editar`, `/biblioteca`; cliente `/mi-entrenamiento`, `/progreso`, `/nutricion`. Migas de pan clickeables en toda pantalla profunda.
- **Mapa pantalla ↔ prototipo:** las 48 pantallas del PDF son el catálogo de vistas; cada modal del prototipo es un diálogo accesible.
- **Móvil primero**; escritorio para superadmin y entrenador. Modo claro y oscuro automático. Accesibilidad WCAG 2.1 AA (etiquetas, foco visible, navegación por teclado, el color nunca es el único indicador).
- **PWA:** manifest, íconos, `display: standalone`, service worker con caché de la aplicación (precache) y de lecturas (stale-while-revalidate); Web Push (VAPID). **Fase 2:** modo sin conexión para registrar series con cola en IndexedDB y sincronización posterior (la hora oficial del registro es la del servidor al sincronizar; definir con producto).
- **Estado:** TanStack Query para datos del servidor; estado local mínimo. Invalidación de caché tras cada mutación.
- **Rendimiento:** *code splitting* por rutas, imágenes optimizadas, gráficas cargadas bajo demanda. Objetivo Lighthouse ≥ 90 en PWA, rendimiento y accesibilidad.

---

## 11. Calidad y pruebas

- **Backend:** `pytest` + `pytest-django` + `factory_boy`; cobertura ≥ 85 % global y 100 % en `services` de reglas críticas (aplazar, reasignar, registro, estados). Pruebas de permisos entre roles y entre entrenadores. Pruebas basadas en propiedades (`hypothesis`) para el algoritmo de aplazamiento. Prueba de inmutabilidad de `SetLog`.
- **Frontend:** Vitest + Testing Library; **E2E con Playwright** de los flujos críticos: invitación y primer ingreso, marcar día y registrar series, solicitar y aprobar aplazamiento, reasignación (retomar y nuevo), agenda.
- **Carga:** k6 sobre agenda, registro de series y gráficas con datos sintéticos de 10.000 clientes.
- **Calidad estática:** `ruff`, `black`, `mypy`, ESLint, Prettier, `pre-commit`; CI obligatoria (lint + tests + migraciones sin conflicto + build) antes de fusionar.
- **Definición de hecho:** código + pruebas + documentación actualizada + migración reversible + OpenAPI al día.

---

## 12. Documentación técnica obligatoria (en `/docs`, versionada con el código)

| Archivo | Contenido |
|---|---|
| `README.md` | Qué es, cómo arrancar en local en < 15 min (`docker compose up`), comandos |
| `docs/ARCHITECTURE.md` | Diagramas C4 (contexto, contenedores, componentes) en Mermaid, decisiones de escalabilidad |
| `docs/adr/NNNN-*.md` | **Registro de decisiones de arquitectura** (por qué Django, JWT, monolito, EAV de medidas, etc.) |
| `docs/DATA_MODEL.md` | ERD en Mermaid, diccionario de datos, índices y restricciones |
| `docs/BUSINESS_RULES.md` | BR-01…BR-33 con su prueba asociada y referencia a las pantallas del PDF |
| `docs/API.md` | Convenciones, ejemplos y enlace al OpenAPI |
| `docs/SECURITY.md` | Modelo de amenazas, permisos por rol, manejo de datos de salud, consentimiento |
| `docs/NOTIFICATIONS.md` | Catálogo de eventos, plantillas y canales |
| `docs/FRONTEND.md` | Estructura, rutas, convenciones de UI, PWA |
| `docs/OPERATIONS.md` | Despliegue, variables de entorno, respaldos, restauración, *runbooks* de incidentes, monitoreo y alertas |
| `docs/TESTING.md` | Estrategia, cómo ejecutar cada suite, datos de prueba |
| `CONTRIBUTING.md` / `CHANGELOG.md` | Flujo de ramas y commits convencionales; historial de cambios |

Reglas: docstrings en servicios públicos, comentarios solo para el "por qué", diagramas generados desde el código cuando sea posible, y **toda decisión no trivial se registra como ADR**.

---

## 13. Estructura del repositorio

```
forma/
├─ backend/
│  ├─ config/ (settings base/dev/prod, urls, celery)
│  ├─ apps/ accounts coaches clients library routines schedule workouts
│  │        postponements progress nutrition billing notifications audit core
│  ├─ tests/ (por app) · pyproject.toml · manage.py
├─ frontend/
│  ├─ src/ app features shared api · public/ (manifest, íconos) · vite.config.ts
├─ docs/ (+ adr/)
├─ docker-compose.yml · Dockerfile.backend · Dockerfile.frontend
├─ .github/workflows/ (ci.yml, deploy.yml)
└─ README.md
```

---

## 14. Plan de entrega por fases

| Fase | Alcance | Criterio de aceptación |
|---|---|---|
| **0. Cimientos** | Repo, Docker, CI, Django+DRF, React+Vite+PWA, OpenAPI, Sentry, `docs/` base | `docker compose up` levanta todo; CI verde; esquema OpenAPI publicado |
| **1. Cuentas** | Usuarios, roles, invitaciones, primer ingreso, entrenadores (límite, suspensión), clientes, reasignación (BR-01…06) | Pruebas de permisos entre roles pasan; reasignar retoma/nuevo según BR-05 |
| **2. Biblioteca y rutinas** | Ejercicios compartidos con detección de duplicados, grupos, editor de rutina, plantillas, nombre automático | BR-07…13 con pruebas; similitud igual al prototipo |
| **3. Agenda y registro** | Sesiones materializadas, horario asignado/real, agenda mes/semana, marcar día, series inmutables, estados | BR-14…20; E2E de registro; agenda < 300 ms |
| **4. Aplazar y cancelar** | Bloque/individual, solicitud y aprobación, cancelación, trazabilidad | BR-21…27; pruebas de propiedades del algoritmo |
| **5. Progreso** | Valoraciones configurables, gráficas por ejercicio y por medida, historial | BR-28…29; gráficas desde `SetLog` reales |
| **6. Nutrición y pagos** | Planes, plantillas, pagos y estados calculados | BR-30…31 |
| **7. Notificaciones y PWA** | Centro de notificaciones, push, correo, instalación PWA | Catálogo completo de la sección 8; Lighthouse ≥ 90 |
| **8. Endurecimiento** | Carga, seguridad, respaldos, documentación final, capacitación | Objetivos de rendimiento cumplidos; auditoría de seguridad; documentación completa |

---

## 15. Decisiones abiertas (confirmar con el responsable del producto)

1. Qué pasa con los aplazamientos al renovar el plan (el prototipo asume: vuelve al horario base).
2. Si el modo bloque puede empujar entrenamientos a la semana siguiente (el prototipo lo permite).
3. Si la cancelación del cliente requiere aprobación (el prototipo: no).
4. Si el equipo forma parte de la identidad del ejercicio (hoy: solo nombre).
5. Medidas configurables por entrenador (se recomienda el modelo EAV de la sección 5).
6. Recuperación de contraseña, datos de emergencia y estatura visible en el perfil.
7. Qué ve el cliente de sus pagos.
8. Modo sin conexión (fase 2): cómo tratar la hora de registro.
9. Canales de notificación por defecto (push, correo) y preferencias del usuario.
10. Hosting definitivo y presupuesto de infraestructura.

---

## 16. Instrucciones iniciales para el agente

1. Lee este documento, el prototipo `forma-prototipo-final.html` y el PDF de pantallas.
2. Crea el repositorio con la estructura de la sección 13 y la **Fase 0**; **no avances de fase sin cumplir el criterio de aceptación**.
3. Implementa primero el **modelo de datos y los servicios de reglas** (secciones 5 y 6) con sus pruebas; después la API; después la interfaz.
4. Mantén `docs/BUSINESS_RULES.md` sincronizado: cada regla BR-xx enlaza a su prueba.
5. Registra cada decisión no trivial como ADR. Ante una ambigüedad de negocio, **pregunta**; no la resuelvas por tu cuenta.
6. Todo lo marcado como SIMULADO en el prototipo (historial, series previas, gráficas, vencimientos, fecha fija) debe construirse con datos reales.
7. Entrega cada fase con: código, pruebas pasando, migraciones, OpenAPI y documentación actualizada.
