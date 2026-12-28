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
WHERE TABLE_NAME = '{BASE}$G_L Entry${APP}$ext'
""")
print("ext cols", [r[0] for r in cur.fetchall()])
cur.execute(f"SELECT * FROM [{BASE}$G_L Entry${APP}$ext] WHERE [Entry No_] IN (1038653, 1038654)")
print("ext rows", cur.fetchall())

cur.execute(f"""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = '{BASE}$Analysis View Entry${APP}'
""")
print("ave cols", [r[0] for r in cur.fetchall()])
cur.execute(f"""
SELECT COUNT(*) FROM [{BASE}$Analysis View Entry${APP}]
WHERE [Entry No_] IN (1038653, 1038654)
""")
print("ave count", cur.fetchone())

cur.execute(f"""
SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME = 'Grepsa$G_L Entry Consolidado$7a7d3479-e693-4f3d-8336-aac424523182'
""")
print("cons cols", [r[0] for r in cur.fetchall()][:20])
try:
    cur.execute("""
    SELECT COUNT(*) FROM [Grepsa$G_L Entry Consolidado$7a7d3479-e693-4f3d-8336-aac424523182]
    WHERE [Document No_] = 'ALCO21-00538' AND [Posting Date] >= '2026-12-01'
    """)
    print("cons count", cur.fetchone())
except Exception as ex:
    print("cons", ex)

cur.execute(f"""
SELECT [No_], Name, [Direct Posting], Blocked FROM [{BASE}$G_L Account${APP}]
WHERE [No_] IN ('600000038', '600000001', '400900001')
""")
print("accounts", cur.fetchall())
cn.close()
