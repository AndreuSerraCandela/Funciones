# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")

def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env

e = load_env()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
    f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
cur.execute("""
SELECT TOP 20 [UserId], COUNT(*) AS Filas,
       SUM(CASE WHEN Seleccionar = 1 THEN 1 ELSE 0 END) AS Seleccionados
FROM [SeleccionRecursos$7a7d3479-e693-4f3d-8336-aac424523182]
GROUP BY [UserId]
ORDER BY Seleccionados DESC, Filas DESC
""")
print("=== seleccion por usuario")
for r in cur.fetchall():
    print(tuple(r))

cur.execute("""
SELECT TOP 8 [UserId], [No_], [Tipo Recurso], Empresa, Seleccionar
FROM [SeleccionRecursos$7a7d3479-e693-4f3d-8336-aac424523182]
WHERE Seleccionar = 1
ORDER BY [UserId], [No_]
""")
print("=== seleccionados")
for r in cur.fetchall():
    print(tuple(r))

cur.execute("""
SELECT [Ruta imagenes] FROM [Malla Publicidad$Resources Setup$437dbf0e-84ff-417a-965d-ed2bb9650972]
""")
print("=== ruta setup")
try:
    for r in cur.fetchall():
        print(r[0])
except Exception as ex:
    print("setup err", ex)

cn.close()
