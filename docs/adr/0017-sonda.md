# 0017 · Frecuencia de la sonda SQL

Aceptado en F0d. Evitar tráfico periódico no solicitado en producción. Compose traduce FORMA_PROBE_SECONDS (desarrollo, 15), FORMA_TEST_PROBE_SECONDS (pruebas, 5) y FORMA_PROD_PROBE_SECONDS (producción, 0) a FORMA_PROBE_SECONDS dentro del proceso. Usar enteros en segundos. Cero omite la entrada periódica sin impedir envíos explícitos. Valores negativos o inválidos detienen la configuración. La expiración es el intervalo menos un segundo con mínimo de uno para limitar trabajo obsoleto. Recrear Beat tras cambios y mantener una sola instancia.
