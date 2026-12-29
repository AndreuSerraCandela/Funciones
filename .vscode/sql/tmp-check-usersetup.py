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
cur.execute("SELECT name FROM sys.tables WHERE name LIKE 'User Setup$%' AND name NOT LIKE '%$ext'")
tables = [r[0] for r in cur.fetchall()]
print("TABLES", tables)
for table in tables:
    cur.execute(f"SELECT TOP 0 * FROM [{table}]")
    cols = [c[0] for c in cur.description]
    wanted = [c for c in cols if c in ("User ID", "Cliente", "Precios", "Prohibiciones", "Comercial", "Tipo Cliente", "Tipo Precios")]
    print(table, wanted)
    if "Cliente" in cols:
        cur.execute(
            f"SELECT [User ID], [Cliente], [Precios], [Prohibiciones], [Comercial] FROM [{table}] WHERE [Cliente] LIKE '%ALDI%' OR [Comercial] LIKE '%Rosa%'"
        )
        for row in cur.fetchall():
            print(tuple(row))
