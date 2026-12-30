# 0024 · Superficie de las imágenes

Se conservan versiones mayores y los siete servicios. Python, Redis y Node usan bases Alpine fijadas por digest y revisiones apk explícitas. Las revisiones desaparecen de los índices activos. Si falla la resolución, revisar sucesora y repetir pruebas y escaneo. No usar etiquetas flotantes. Las etiquetas de Redis se separan por proyecto para evitar sustituciones al ejecutar pruebas.

npm ci instala el bloqueo antes de retirar npm y su copia de tar 7.5.22 de la vista final. Node ejecuta scripts con --run. Los bytes de instalación siguen en capas anteriores. No usar la imagen de desarrollo en producción. Nginx recibe los estáticos. Grype inspecciona el sistema de archivos efectivo.

PostgreSQL sigue en Debian. El volumen existente usa en_US.utf8 y glibc 2.36. Cambiar a musl puede alterar ordenación e índices. Se requiere validar previamente restauración, colación, índices y reversión sobre copia aislada. Ninguna sustitución del volumen actual queda autorizada. No se ha descartado ninguna alerta por posible parche retroportado.
