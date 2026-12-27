# 0006 · Aislamiento por proyecto y red

Aceptado en F0b. Usar recursos gestionados por Compose sin nombres globales ni volúmenes externos. La red data es interna y reserva PostgreSQL y Redis a procesos de confianza. La red app permite proxy y salida de backend y worker a proveedores autorizados. Una red de correo de desarrollo separa Mailpit del frontend. El navegador entra por loopback. La separación de redes no reemplaza autorización ni filtrado de egreso en el despliegue.
