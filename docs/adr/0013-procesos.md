# 0013 · Salud y recuperación de procesos

Aceptado en F0c. El perfil apps queda solo para el frontend, hasta F0e. Separar la respuesta HTTP del proceso web, el ping dirigido al worker y la marca temporal del bucle de planificación de la comprobación de dependencias y del estado de migraciones. No introducir rutas de salud antes de F0d.

Una única instancia de Beat abre un bloqueo exclusivo en el volumen de calendario local y sincroniza cada envío. Este bloqueo no coordina máquinas con volúmenes distintos. Una tarea consulta el reloj de PostgreSQL y escribe evidencia técnica temporal en Redis 1. No requiere un backend de resultados ni tablas adicionales. TTL de 120 s y periodo de 15 s, sin datos personales. Los reintentos ante conectividad fallida son acotados a cuatro con esperas de 2, 4, 8 y 16 segundos. Una ejecución programada obsoleta puede expirar antes. En tareas futuras añadir dispersión para cargas concurrentes.

Celery puede repetir o perder entregas en condiciones de caída. Usar claves de idempotencia durables, atomicidad en servicios y publicación tras confirmar la transacción. Para acciones críticas prever reconciliación. La caché de sondas no constituye un registro de entrega de negocio.
