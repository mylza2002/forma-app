# 0002 · Usuario desde la primera migración

Aceptado para F0c. Cambiar el modelo de usuario después de crear claves externas complicaría la migración. Configurar AUTH_USER_MODEL desde el inicio, UUID, correo identificador y restricción única sobre Lower(email) en PostgreSQL. Roles SUPERADMIN, TRAINER y CLIENT. Probar colisiones de mayúsculas directamente en base de datos y reversión. Reservar autenticación e invitaciones para F1.
