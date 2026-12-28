# 0012 · Identidad y fecha de negocio

Aceptado en F0c. El rol del producto no concede acceso a herramientas Django. AbstractBaseUser y PermissionsMixin conservan gestión estándar de hashes y privilegios internos. El manager normaliza el correo eliminando espacios exteriores y pasando a minúsculas. Las escrituras ordinarias del modelo siguen el mismo criterio. El índice de expresión Lower protege incluso operaciones masivas que omiten save. Se mantiene unique en el identificador requerido por Django. El coste es un segundo índice.

Los instantes se almacenan en UTC con USE_TZ. Las fechas de calendario se calculan desde un instante consciente mediante la zona de negocio configurada, independientemente de la zona activa de presentación. No interpretar una fecha de calendario como medianoche UTC.
