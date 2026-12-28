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
SELECT name FROM sys.tables
WHERE name LIKE '%SeleccionRecursos%' OR name LIKE '%Selecci%nRecursos%' OR name LIKE '%Report Layout Selection%'
ORDER BY name
""")
print("=== tables")
for r in cur.fetchall():
    print(r[0])

print("=== layout selection 50038")
cur.execute("""
SELECT [Report ID], [Company Name], [Report Name], Type, [Custom Report Layout Code]
FROM [Report Layout Selection$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

print("=== custom layouts 50038")
cur.execute("""
SELECT Code, [Report ID], [Company Name], Type, Description, [Built-In], [App ID],
       DATALENGTH(Layout) AS LayoutBytes
FROM [Custom Report Layout$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

cn.close()
