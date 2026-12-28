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

print("=== Email Scenario columns ===")
cur.execute("""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Malla Publicidad$Email Scenario$63ca2fa4-4f03-4f2b-a480-172fef340d3f'
ORDER BY ORDINAL_POSITION
""")
for r in cur.fetchall():
    print(r[0])

print("=== Email Scenario rows Malla Publicidad ===")
cur.execute("""
SELECT * FROM [Malla Publicidad$Email Scenario$63ca2fa4-4f03-4f2b-a480-172fef340d3f]
""")
cols = [c[0] for c in cur.description]
print(cols)
for r in cur.fetchall():
    print(tuple(r))

print("=== Email Related Record columns ===")
cur.execute("""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Malla Publicidad$Email Related Record$63ca2fa4-4f03-4f2b-a480-172fef340d3f'
ORDER BY ORDINAL_POSITION
""")
for r in cur.fetchall():
    print(r[0])

print("=== Sent Email columns ===")
cur.execute("""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Malla Publicidad$Sent Email$63ca2fa4-4f03-4f2b-a480-172fef340d3f'
ORDER BY ORDINAL_POSITION
""")
for r in cur.fetchall():
    print(r[0])

print("=== FPR jobs ===")
cur.execute("""
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME LIKE '%$Job Queue Entry$%' AND TABLE_NAME NOT LIKE '%VSIFT%' AND TABLE_NAME NOT LIKE '%Buffer%'
""")
tables = [r[0] for r in cur.fetchall()]
for t in tables:
    company = t.split("$Job Queue Entry$")[0]
    cur.execute(f"""
    SELECT [Object Type to Run], [Object ID to Run], [Object Caption to Run], [Status], [Description], [No_ of Minutes between Runs]
    FROM [{t}]
    WHERE [Object ID to Run] = 7001116 OR [Description] LIKE '%Fpr%' OR [Description] LIKE '%FPR%'
    """)
    rows = cur.fetchall()
    if rows:
        print(company, rows)

print("=== related records purchase header sample ===")
cur.execute("""
SELECT TOP 5 [Email Message Id], [Table ID], [System ID], [Relation Type]
FROM [Malla Publicidad$Email Related Record$63ca2fa4-4f03-4f2b-a480-172fef340d3f]
WHERE [Table ID] = 38
ORDER BY [$systemCreatedAt] DESC
""")
for r in cur.fetchall():
    print(tuple(r))

print("count related purchase", end=" ")
cur.execute("""
SELECT COUNT(*) FROM [Malla Publicidad$Email Related Record$63ca2fa4-4f03-4f2b-a480-172fef340d3f]
WHERE [Table ID] = 38
""")
print(cur.fetchone()[0])

cn.close()
