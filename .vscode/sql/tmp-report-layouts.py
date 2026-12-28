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

print("=== Report Layout Definition 50038")
cur.execute("""
SELECT [Report ID], Name, Caption, [Layout Format], [MIME Type], Description, [IsObsolete],
       DATALENGTH(Layout) AS LayoutBytes
FROM [Report Layout Definition]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

print("=== Tenant Report Layout 50038")
cur.execute("""
SELECT [Report ID], Name, [App ID], Caption, [Company Name], [Layout Format], [IsObsolete],
       DATALENGTH(Layout) AS LayoutBytes
FROM [Tenant Report Layout]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

print("=== Tenant Report Layout Selection 50038")
cur.execute("""
SELECT [Report ID], [Company Name], [User ID], [Layout Name], [App ID]
FROM [Tenant Report Layout Selection]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

print("=== Report Layout Selection Malla Publicidad")
cur.execute("""
SELECT [Report ID], [Company Name], [Report Name], Type, [Custom Report Layout Code]
FROM [Malla Publicidad$Report Layout Selection$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

print("=== Custom Report Layout Malla Publicidad 50038")
cur.execute("""
SELECT Code, [Report ID], [Company Name], Type, Description, [Built-In], [App ID],
       DATALENGTH(Layout) AS LayoutBytes, [Layout Last Updated]
FROM [Malla Publicidad$Custom Report Layout$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Report ID] = 50038
""")
for r in cur.fetchall():
    print(tuple(r))

cn.close()
