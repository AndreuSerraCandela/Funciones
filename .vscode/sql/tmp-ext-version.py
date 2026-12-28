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
SELECT Name, Publisher,
       [Version Major], [Version Minor], [Version Build], [Version Revision],
       [Published As]
FROM [NAV App Installed App]
WHERE Name IN ('Funciones', 'Malla Wave 2.0')
ORDER BY Name
""")
print("installed")
for r in cur.fetchall():
    print(f"{r[0]} {r[2]}.{r[3]}.{r[4]}.{r[5]} publishedAs={r[6]}")

cur.execute("""
SELECT Name,
       [Version Major], [Version Minor], [Version Build], [Version Revision]
FROM [NAV App Published App]
WHERE Name IN ('Funciones', 'Malla Wave 2.0')
ORDER BY Name, [Version Major], [Version Minor], [Version Build], [Version Revision]
""")
print("published")
for r in cur.fetchall():
    print(f"{r[0]} {r[1]}.{r[2]}.{r[3]}.{r[4]}")

cur.execute("""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME LIKE '%SeleccionRecursos%'
  AND COLUMN_NAME LIKE '%Mapa%'
""")
print("mapa columns", cur.fetchall())
cn.close()
