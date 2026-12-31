# 0003 · Sesión y privacidad

Aceptado como diseño. La suspensión debe invalidar accesos vigentes y los dispositivos pueden ser compartidos. Usar JWT en cookies con CSRF explícito, comprobar vigencia de cuenta y vínculo en cada solicitud protegida y revocar renovaciones. Implica consultar estado actual incluso con firma válida. Solo recursos estáticos en caché persistente. Ver [seguridad](../SECURITY.md).
