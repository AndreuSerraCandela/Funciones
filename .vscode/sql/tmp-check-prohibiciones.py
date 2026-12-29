# -*- coding: utf-8 -*-
import pyodbc
from pathlib import Path

env = {}
for line in Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.strip().startswith("#"):
        k, v = line.split("=", 1)
        env[k] = v.strip()

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
    f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']}"
)
cur = conn.cursor()
ids = ("01-02001-02", "18-00050-01", "44-01601-05")
sel = "SeleccionRecursos$7a7d3479-e693-4f3d-8336-aac424523182"
print("SELECCION")
cur.execute(
    f"""
    SELECT [No_], [Empresa], [UserId], [Name], [Tipo Recurso], [Prohibiciones], [Tiene Prohibiciones], [Seleccionar]
    FROM [{sel}]
    WHERE [No_] IN (?, ?, ?)
    ORDER BY [UserId], [No_]
    """,
    ids,
)
for row in cur.fetchall():
    print(tuple(row))

print("RESOURCE MALLA")
res = "Malla Publicidad$Resource$437dbf0e-84ff-417a-965d-ed2bb9650972"
cur.execute(f"SELECT TOP 0 * FROM [{res}]")
cols = [c[0] for c in cur.description]
prob_cols = [c for c in cols if "Prohib" in c or c in ("No_", "Name", "Tipo Recurso")]
print("prob cols", [c for c in cols if "Prohib" in c])
cur.execute(
    f"""
    SELECT [No_], [Name], [Prohibiciones], [Tiene Prohibiciones]
    FROM [{res}]
    WHERE [No_] IN (?, ?, ?)
    """,
    ids,
)
for row in cur.fetchall():
    print(tuple(row))

print("USER SETUP ALDI / ROSA")
# User Setup is not company specific typically
cur.execute("SELECT name FROM sys.tables WHERE name LIKE 'User Setup$%' AND name NOT LIKE '%$ext'")
print("usersetup tables", [r[0] for r in cur.fetchall()])
