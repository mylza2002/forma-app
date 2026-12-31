# 0007 · Proxy de mismo origen

Aceptado en F0b. Vite en F0e y Nginx en producción conservarán /api/ al reenviar a backend:8100. Solo el proxy publica la aplicación. Conservar Host, sobrescribir cabeceras de reenvío y confiar solo en un terminador TLS controlado. La SPA no debe interceptar errores de API. Verificar cookies y CSRF en F1. No habilitar CORS general.
