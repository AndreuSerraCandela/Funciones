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
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Malla Publicidad$Job Queue Entry$437dbf0e-84ff-417a-965d-ed2bb9650972'
ORDER BY ORDINAL_POSITION
""")
print("cols", [r[0] for r in cur.fetchall()])

cur.execute("""
SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_NAME LIKE '%$Job Queue Entry$437dbf0e-84ff-417a-965d-ed2bb9650972'
  AND TABLE_NAME NOT LIKE '%VSIFT%' AND TABLE_NAME NOT LIKE '%Buffer%'
""")
for (t,) in cur.fetchall():
    company = t.split("$")[0]
    cur.execute(f"""
    SELECT [Object Type to Run], [Object ID to Run], [Status], [Description],
           [No_ of Minutes between Runs], [Run on Mondays], [Earliest Start Date_Time]
    FROM [{t}]
    WHERE [Object ID to Run] = 7001116
    """)
    rows = cur.fetchall()
    if rows:
        print(company)
        for r in rows:
            print(" ", tuple(r))

print("--- related purchase ---")
cur.execute("""
SELECT COUNT(*) FROM [Malla Publicidad$Email Related Record$63ca2fa4-4f03-4f2b-a480-172fef340d3f]
WHERE [Table Id] = 38
""")
print("count", cur.fetchone()[0])
cur.execute("""
SELECT TOP 8 r.[Email Message Id], r.[Relation Type], s.[Description], s.[Date Time Sent], s.[Sent From]
FROM [Malla Publicidad$Email Related Record$63ca2fa4-4f03-4f2b-a480-172fef340d3f] r
LEFT JOIN [Malla Publicidad$Sent Email$63ca2fa4-4f03-4f2b-a480-172fef340d3f] s
  ON s.Id = r.[Email Message Id]
WHERE r.[Table Id] = 38
ORDER BY r.[$systemCreatedAt] DESC
""")
for r in cur.fetchall():
    print(tuple(r))
cn.close()
