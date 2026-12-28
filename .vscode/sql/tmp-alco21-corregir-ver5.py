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

for tbl in ("Job Ledger Entry", "Res_ Ledger Entry", "Value Entry"):
    name = f"{BASE}${tbl}${APP}"
    cur.execute("SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME = ?", name)
    if not cur.fetchone()[0]:
        print("missing", tbl)
        continue
    cur.execute(f"""
    SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = ? AND COLUMN_NAME IN ('Document No_', 'Posting Date', 'Entry No_', 'Total Cost', 'Amount', 'Quantity', 'Cost Amount (Actual)')
    """, name)
    print(tbl, [r[0] for r in cur.fetchall()])

cur.execute(f"""
SELECT [Entry No_], [Posting Date], [Document No_], [Job No_], [No_], Quantity, [Total Cost], [Line Amount]
FROM [{BASE}$Job Ledger Entry${APP}]
WHERE [Document No_] = 'ALCO21-00538'
ORDER BY [Entry No_]
""")
print("job")
for r in cur.fetchall():
    print(r)

cur.execute(f"""
SELECT [Entry No_], [Posting Date], [Document No_], [Resource No_], Quantity, [Total Cost]
FROM [{BASE}$Res_ Ledger Entry${APP}]
WHERE [Document No_] = 'ALCO21-00538'
ORDER BY [Entry No_]
""")
print("res")
for r in cur.fetchall():
    print(r)
cn.close()
