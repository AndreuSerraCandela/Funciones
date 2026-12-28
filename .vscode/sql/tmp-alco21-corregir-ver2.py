# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
BASE = "Grepsa"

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

cur.execute(f"""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = '{BASE}$G_L Entry${APP}'
ORDER BY ORDINAL_POSITION
""")
print("gl cols", [r[0] for r in cur.fetchall()])

cur.execute(f"""
SELECT * FROM [{BASE}$G_L Entry${APP}]
WHERE [Entry No_] IN (1038653, 1038654, 758910, 758911, 758913)
ORDER BY [Entry No_]
""")
cols = [d[0] for d in cur.description]
for row in cur.fetchall():
    print("---", row[0])
    for c, v in zip(cols, row):
        if v not in (None, "", 0, False) and str(v) not in ("0", "0.00", "1753-01-01 00:00:00"):
            print(f"  {c}={v}")

cur.execute(f"""
SELECT [Dimension Set ID], [Dimension Code], [Dimension Value Code]
FROM [{BASE}$Dimension Set Entry${APP}]
WHERE [Dimension Set ID] IN (506, 2206, 15250, 15984)
ORDER BY [Dimension Set ID], [Dimension Code]
""")
print("=== dims")
for r in cur.fetchall():
    print(tuple(r))

cur.execute(f"""
SELECT name FROM sys.tables
WHERE name LIKE '{BASE}$G_L Register%' OR name LIKE '{BASE}$Analysis View%'
   OR name LIKE '{BASE}$G_L Entry%'
ORDER BY name
""")
print("=== related tables")
for r in cur.fetchall():
    print(r[0])

cur.execute(f"""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = '{BASE}$G_L Register${APP}'
""")
print("register cols", [r[0] for r in cur.fetchall()])

cn.close()
