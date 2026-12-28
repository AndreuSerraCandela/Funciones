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

print("=== columnas Intercambio ===")
cur.execute("""
SELECT COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Intercambio$7a7d3479-e693-4f3d-8336-aac424523182'
ORDER BY ORDINAL_POSITION
""")
for r in cur.fetchall():
    print(r[0], r[1])

print("=== columnas Intercambio x Empresa ===")
cur.execute("""
SELECT COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Intercambio x Empresa$7a7d3479-e693-4f3d-8336-aac424523182'
ORDER BY ORDINAL_POSITION
""")
for r in cur.fetchall():
    print(r[0], r[1])

print("=== tablas email / escenario ===")
cur.execute("""
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME LIKE '%Email Scenario%'
   OR TABLE_NAME LIKE '%Sent Email%'
   OR TABLE_NAME LIKE '%Email Related%'
ORDER BY TABLE_NAME
""")
for r in cur.fetchall():
    print(r[0])

print("=== job queue Fpr ===")
cur.execute("""
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME LIKE '%Job Queue Entry%' AND TABLE_NAME NOT LIKE '%VSIFT%'
ORDER BY TABLE_NAME
""")
for r in cur.fetchall():
    print(r[0])

cn.close()
