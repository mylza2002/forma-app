# Controles requeridos · pendientes de implementación

- JWT de acceso breve y renovación rotatoria solo en cookies HttpOnly, SameSite y Secure en producción. Prohibido localStorage y sessionStorage. Exigir token CSRF y comprobar origen en operaciones inseguras.
- Validar rol, objeto, vínculo activo y estado de cuenta en cada solicitud. Al suspender, invalidar sesiones y renovaciones del entrenador y sus clientes incluso con tokens emitidos. Probar acceso cruzado y tokens anteriores.
- Invitación individual de un uso por 72 horas, Argon2 y consentimiento versionado en F1. Auditar acciones críticas sin secretos.
- Nunca persistir datos personales o de salud en cachés PWA. Excluir tokens, cookies, cuerpos sensibles, credenciales e identificadores personales de logs, métricas y Sentry. Sentry desactivado salvo configuración explícita.
- Restringir servicios internos a la red privada. Excluir herramientas de desarrollo y bloquear seed_demo en producción incluso por invocación directa. Ningún secreto real en Git.

## Alta segura de superadmin prevista

Tras migrar y habilitar la gestión de cuentas, un operador autorizado abrirá una consola privada del backend en el ambiente verificado. El titular ejecutará createsuperuser de forma interactiva con correo individual y contraseña única de gestor seguro, sin argumentos secretos ni contraseñas compartidas. Verificar rol SUPERADMIN, acceso, registro de auditoría y cierre de consola. Nunca usar semillas para crear acceso productivo. Validar este procedimiento antes de habilitarlo.
