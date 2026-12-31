# Interfaz de FORMA

[Verificación de F0e](F0E.md) · [Navegación](adr/0018-web.md) · [PWA](adr/0019-pwa.md)

El [prototipo](references/FORMA%20%C2%B7%20Prototipo%20final.html) define cabecera, pestañas, accesos de demostración, fondo y acento, tipografía Hanken Grotesk y cambio a dos columnas por encima de 700 px. Se contrastaron las anotaciones del PDF y la sección 10 del contrato. Se reproducen únicamente las estructuras sin formulario de acceso, identidad real, avisos simulados ni contenido de dominio. El [mapa de pantallas](SCREEN_MAP.md) no gana pantallas funcionales.

| Área | Inicio | Estructura adicional |
|---|---|---|
| Superadmin | /panel | /entrenadores, /clientes y /biblioteca |
| Entrenador | /agenda | El acceso compartido a clientes y biblioteca dependerá del rol autenticado |
| Cliente | /mi-entrenamiento | /progreso y /nutricion |

La raíz muestra accesos de revisión. Las rutas profundas con identificadores, permisos y redirecciones por identidad esperan sus fases. Todas las páginas de estructura consumen la disponibilidad real y no contienen datos privados. No usar la selección de ruta como autorización.

## Código bajo frontend/src

- app contiene el árbol de rutas y la composición de React con carga diferida del espacio de navegación. main.tsx monta React 18 y QueryClientProvider.
- features/navigation aporta la cabecera y las pestañas. Agrupar componentes, hooks y llamadas de cada dominio futuro en features por dominio.
- shared/ui incluye botón, estados de carga, vacío y fallo recuperable, y diálogo de confirmación nativo con cancelación por Escape. Desmontarlo al resolver la decisión. Mantener foco visible, nombres accesibles y navegación por teclado.
- api/client limita GET a rutas generadas, valida el cuerpo, respeta cancelación y correlaciona el error. Regenerar schema.d.ts únicamente mediante [el generador](../tools/api/contract.py).
- style.css usa Tailwind y variables del prototipo. Compatibilidad con modo oscuro automático y áreas seguras. Usar es-CO y COP para importes futuros.

La PWA se genera en el build. El modo Vite de desarrollo usa el proxy de mismo origen sin service worker. Solo la compilación estática pasa a Nginx. No se ofrece flujo sin conexión.
