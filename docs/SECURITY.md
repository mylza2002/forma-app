# Controles requeridos · pendientes de implementación

## Infraestructura disponible en F0d

El contexto Docker permite la configuración Nginx, archivos Python del backend, bloqueos, pyproject.toml y los dos manifiestos npm de tools/api. En producción se excluyen Swagger y las rutas de documentación. DRF exige identidad por defecto. Las sondas públicas omiten diagnósticos internos. Docker recibe también los archivos de control que necesita para construir. Mantener COPY selectivo y prohibir secretos en capas, ARG o ENV de construcción. Revisar [pruebas de imágenes](F0B.md). No compartir salidas completas de inspect o config, que pueden incluir variables de ejecución. Restringir acceso al daemon y al archivo .env.

Mailpit sin autenticación se limita a loopback y a una red de desarrollo. Usar solo correo sintético. Eliminar esa red de cualquier despliegue externo. Redis queda en la red data sin publicación. La separación lógica de bases no proporciona aislamiento de seguridad.

En desarrollo y pruebas el usuario inicial de PostgreSQL tiene privilegios de administración. El proceso de aplicación usa forma_app y los cambios de esquema usan forma_migrator. Producción exige credenciales de administración y aplicación independientes. Los roles se verificaron en PostgreSQL local. Los secretos del proveedor siguen pendientes. No desplegar estas bases de imagen como aplicaciones terminadas.

## Repositorio público

Cualquier persona puede leer, clonar y redistribuir técnicamente el contenido publicado, incluidos el historial, los metadatos de autor y los cambios en PR en borrador. Tratar comentarios, logs y artefactos de CI como públicos. Las copias externas pueden sobrevivir a una retirada. Mantener la visibilidad actual salvo autorización expresa del responsable.

Los tres originales de docs/references/ están autorizados expresamente para publicación. No adjuntar otros originales, manifiestos privados, capturas con datos reales, archivos de entorno, volcados, claves ni configuraciones ajenas. Revisar el índice y todos los commits salientes, incluidos archivos después eliminados. Si hay una exposición, detener la publicación, avisar por canal privado, revocar o rotar secretos comprometidos y coordinar la retirada. No reescribir historial sin permiso.

### Criterio obligatorio de F0g

Instalar y probar un control local pre-push que bloquee referencias no autorizadas y manifiestos por ruta, nombre y huella privada local incluso tras renombrado, junto con patrones de archivos sensibles y un detector de secretos. Cubrir ramas nuevas, etiquetas y todos los commits salientes. No publicar el manifiesto ni imprimir coincidencias sensibles. Documentar la instalación, las limitaciones en clones sin originales y el riesgo de omitir hooks. Probar con muestras sintéticas permitidas y prohibidas, incluida una eliminada en otro commit. Repetir los controles públicos en CI antes de integrar. La CI posterior al push no impide la primera exposición.

- JWT de acceso breve y renovación rotatoria solo en cookies HttpOnly, SameSite y Secure en producción. Prohibido localStorage y sessionStorage. Exigir token CSRF y comprobar origen en operaciones inseguras.
- Validar rol, objeto, vínculo activo y estado de cuenta en cada solicitud. Al suspender, invalidar sesiones y renovaciones del entrenador y sus clientes incluso con tokens emitidos. Probar acceso cruzado y tokens anteriores.
- Invitación individual de un uso por 72 horas, Argon2 y consentimiento versionado en F1. Auditar acciones críticas sin secretos.
- Nunca persistir datos personales o de salud en cachés PWA. Excluir tokens, cookies, cuerpos sensibles, credenciales e identificadores personales de logs, métricas y Sentry. Sentry desactivado salvo configuración explícita.
- Restringir servicios internos a la red privada. Excluir herramientas de desarrollo y bloquear seed_demo en producción incluso por invocación directa. Ningún secreto real en Git.

## Alta segura de superadmin prevista

El rol de producto SUPERADMIN no implica is_staff ni is_superuser. Reservar el comando interactivo `docker compose exec backend python manage.py createsuperuser` para un administrador interno explícitamente autorizado. No usarlo para un superadmin solo funcional. Para este último esperar al flujo de alta de F1. No pasar claves por línea de comandos ni crear usuarios durante el arranque.

En producción exigir FORMA_PROD_HSTS_POLICY. Elegir host para limitar HSTS al host durante 3600 segundos. Django advierte W005 y W021 en ese caso. Elegir preload solo tras verificar TLS permanente de todos los subdominios y autorizar el alcance de un año. El encabezado no inscribe automáticamente ningún dominio. La prueba estricta usa example.invalid. Nunca exponer Gunicorn fuera de un proxy confiable.

Tras migrar y habilitar la gestión de cuentas, un operador autorizado abrirá una consola privada del backend en el ambiente verificado. El titular ejecutará createsuperuser de forma interactiva con correo individual y contraseña única de gestor seguro, sin argumentos secretos ni contraseñas compartidas. Verificar rol SUPERADMIN, acceso, registro de auditoría y cierre de consola. Nunca usar semillas para crear acceso productivo. Validar este procedimiento antes de habilitarlo.

## Aplicación web

El contexto de compilación incorpora código web, estilos, pruebas unitarias y manifiestos permitidos expresamente en .dockerignore. Excluir dependencias locales, resultados, referencias, archivos de entorno y credenciales. El navegador no guarda sesiones, cuerpos de API ni información de salud en almacenamiento persistente. Ver [política PWA](adr/0019-pwa.md). Revisar que futuros recursos estáticos de compilación nunca contengan datos personales. No publicar el entorno de demostración como aplicación autenticada.

## F0f

Consultar [defensa](adr/0021-defensa.md), [telemetría](adr/0022-telemetria.md) y [auditorías con riesgos residuales](F0F.md). Aplicar la [lista de despliegue de Django](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/). Producción exige clave Django independiente, host válido y contraseña de aplicación distinta con mínimo 24 caracteres y ocho caracteres diferentes. Generar credenciales aleatorias con un gestor de secretos y rotarlas en PostgreSQL y en el proveedor de configuración. Nunca pegar el resultado completo de Compose config, inspect o logs en un PR. Para Sentry mantener desactivada la recopilación de datos personales y revisar [filtrado de eventos](https://docs.sentry.io/platforms/javascript/guides/react/configuration/filtering/). Seguir el [modelo de seguridad de Prometheus](https://prometheus.io/docs/operating/security/).

## Publicación y auditoría

Instalar los [hooks](../CONTRIBUTING.md) en cada clon. Un push a un repositorio público expone inmediatamente el contenido. Actions detecta incidencias después de publicar. Ante una filtración revocar el secreto, avisar al responsable y acordar saneamiento. No publicar evidencias con valores sensibles. Ver [política](adr/0023-ci.md), [imágenes](adr/0024-imagenes.md) y [riesgos abiertos](F0G.md). HSTS definitivo sigue condicionado al dominio y al alojamiento.
