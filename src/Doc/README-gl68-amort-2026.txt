Corrección dimensiones movimientos 68* amortización 2026 (29 AF)
================================================================

Ficheros (descarga desde el explorador del hub / Git, carpeta src/Doc):

  gl68-dimensiones-amort-2026.zip     → .py generador + .sql (recomendado)
  update-gl68-dimensiones-amort-2026.sql → 211 UPDATE base + 211 UPDATE $ext (ROLLBACK al final)
  gen_update_gl68_dims_2026.py        → regenera el .sql contra SQL Malla2009 (solo lectura)

Uso del SQL:
  1. Abrir en SSMS contra Malla Publicidad / Malla2009.
  2. Ejecutar; revisar resultados.
  3. Cambiar ROLLBACK TRANSACTION por COMMIT TRANSACTION cuando valides.

Uso del generador (solo en PC con AgenteBc y acceso a 192.168.10.190):

  python gen_update_gl68_dims_2026.py

Generado: 2026-12-01