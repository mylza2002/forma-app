# Controles requeridos · pendientes de implementación

## Infraestructura disponible en F0b

El contexto Docker permite únicamente la configuración Nginx. Docker recibe también los archivos de control que necesita para construir. Mantener COPY selectivo y prohibir secretos en capas, ARG o ENV de construcción. Revisar [pruebas de imágenes](F0B.md). No compartir salidas completas de inspect o config, que pueden incluir variables de ejecución. Restringir acceso al daemon y al archivo .env.

Mailpit sin autenticación se limita a loopback y a una red de desarrollo. Usar solo correo sintético. Eliminar esa red de cualquier despliegue externo. Redis queda en la red data sin publicación. La separación lógica de bases no proporciona aislamiento de seguridad.

En desarrollo y pruebas el usuario inicial de PostgreSQL tiene privilegios de administración. Antes de utilizar datos reales, aprovisionar un rol de mínimos privilegios separado del rol migrador. Producción exige credenciales de administración y aplicación independientes. La creación y validación de roles y los secretos del proveedor siguen pendientes. No desplegar estas bases de imagen como aplicaciones terminadas.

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

Tras migrar y habilitar la gestión de cuentas, un operador autorizado abrirá una consola privada del backend en el ambiente verificado. El titular ejecutará createsuperuser de forma interactiva con correo individual y contraseña única de gestor seguro, sin argumentos secretos ni contraseñas compartidas. Verificar rol SUPERADMIN, acceso, registro de auditoría y cierre de consola. Nunca usar semillas para crear acceso productivo. Validar este procedimiento antes de habilitarlo.
