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
SELECT [Line No_], Type, [No_], Description, Quantity, [Qty_ Rcd_ Not Invoiced],
       [Direct Unit Cost], [Unit Cost (LCY)], [Line Amount], Amount
FROM [{BASE}$Purchase Line Archive${APP}]
WHERE [Document Type] = 1 AND [Document No_] = 'ALCO21-00538'
ORDER BY [Line No_]
""")
print("=== archive")
rows = cur.fetchall()
print("n", len(rows))
for r in rows:
    print(tuple(r))

cur.execute(f"""
SELECT [Entry No_], [G_L Account No_], Amount, [Posting Date], [User ID], [Source Code]
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] = 'ALCO21-00538' AND [Entry No_] >= 1038653
""")
print("=== undo entries detail")
for r in cur.fetchall():
    print(tuple(r))

# other receipts undone today by same user with full reversal?
cur.execute(f"""
SELECT [Document No_], COUNT(*) n, MIN([Posting Date]), SUM(CASE WHEN Amount > 0 THEN Amount ELSE 0 END)
FROM [{BASE}$G_L Entry${APP}]
WHERE [User ID] LIKE '%JUAN.AZC%' AND [Posting Date] >= '2026-12-01' AND [Document Type] = 22
GROUP BY [Document No_]
ORDER BY MIN([Entry No_])
""")
print("=== receipts posted recently by user")
for r in cur.fetchall():
    print(tuple(r))
cn.close()
