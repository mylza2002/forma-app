# 0011 · Roles PostgreSQL y volumen existente

Aceptado en F0c. El volumen de F0b conserva al administrador inicial configurado en POSTGRES_USER. Evitamos un cambio de propietario global o reinicialización. El comando provision, exclusivo de una instancia dedicada a FORMA, usa el socket del contenedor y una transacción para crear pg_trgm en public, preparar roles y reservar el esquema forma al migrador. No crear objetos de aplicación en public. El orden de búsqueda es forma, public.

El rol de migración se activa solo para el proceso efímero de migrate. Las credenciales se pasan por entrada estándar y se prohíben los retrocesos en desarrollo y producción desde el atajo. Los permisos futuros son del propietario que crea los objetos. Los servicios web y de tareas reciben solo el rol de aplicación. La tabla django_migrations queda de lectura para la aplicación tras el comando explícito. Revisar las concesiones antes de incorporar tablas inmutables en fases posteriores.
