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

## Decisión temporal de desarrollo en F0g

[OpenVEX](forma.vex.json) documenta exposición y no concede permisos. El inventario de [vex.py](../docker/scripts/vex.py) comprende 176 combinaciones imagen, paquete, versión, CVE y severidad. Las [136 de PostgreSQL](F0G1.csv) conservan el [análisis individual](F0G1.md). Entre las 55 CVE distintas, 50 se tratan conservadoramente como afectadas, 2 en investigación y 3 fuera de la ruta de ejecución verificada. No se filtra ninguna de Grype.

- CVE-2026-157324 implica inyección de variables en [BusyBox httpd con CGI](https://nvd.nist.gov/vuln/detail/CVE-2026-157324). Ninguno de los siete servicios ejecuta ese servidor. Revisar si se incorpora CGI.
- CVE-2026-120664 puede afectar la validación de certificados con extensiones RFC 3779 inválidas. Limitar conexiones y autoridades de confianza. No procesar cadenas aportadas por usuarios.
- CVE-2026-156562 afecta deserialización de conjuntos vectoriales en Redis. Impedir importaciones RDB ajenas, conservar la red privada y restringir productores de tareas. Posible corrupción de memoria.
- CVE-2026-154739 y CVE-2026-154740 afectan SQLite FTS5. La biblioteca acompaña a Python, sin base SQLite en FORMA. No habilitar índices ni importar bases externas.
- En PostgreSQL permanecen riesgos de corrupción de memoria, denegación de servicio y ejecución de código condicionados a las rutas enumeradas en F0G1. No ejecutar SQL ni restauraciones de procedencia desconocida. Solo datos sintéticos en desarrollo y pruebas.

La revisión de APK no encontró actualizaciones para los paquetes afectados. Se mantienen los bloqueos y auditorías de Python, npm y Workbox. Se requiere revisión inmediata si aparece un parche, cambia la exposición o se sospecha explotación.

### Activación solo tras aprobación expresa del titular

Propuesta limitada a desarrollo local y pruebas aisladas desde 2026-12-30 hasta 2027-01-29 00:00 UTC exclusivo, sin renovación tácita. Responsable de aceptación y revocación, propietario del repositorio. Registrar aprobación en PR 1 y configurar la variable de repositorio FORMA_DEV_VEX_APPROVAL con la huella impresa por el trabajo de integración tras revisar el diff. No es un secreto. Eliminarla y repetir CI para revocar. Reejecutar desde una nueva ejecución de PR si GitHub conserva variables antiguas. La huella cubre Dockerfiles, Compose, matriz, VEX, política, escáner y workflow. El control compara también cada versión y severidad real. No permite nuevos hallazgos altos o críticos, versiones distintas ni correcciones detectadas. Una excepción requiere nueva revisión tras cualquier cambio de alcance. Revisar modificaciones de CI antes de aprobar cada PR.

El workflow evalúa PR, push a main y revisión diaria a las 08:17 UTC tras llegar a la rama por defecto. Mientras esté en borrador solo hay reevaluación en cambios del PR. La ejecución manual y el comando de producción siempre usan --gate, sin consultar la autorización. Exigir ejecución manual verde del SHA de lanzamiento antes de desplegar. No existe despliegue automático. Mantener bloqueada producción ante cualquier alerta crítica o alta, fallo de auditoría o HSTS pendiente.

~~~powershell
python docker/scripts/test_vex.py
python docker/scripts/audit-images.py --development
python docker/scripts/audit-images.py --gate
~~~
