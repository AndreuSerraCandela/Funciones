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

line = f"{BASE}$Purch_ Rcpt_ Line${APP}"
cur.execute(f"""
SELECT [Line No_], Type, [No_], Description, Quantity, [Quantity Invoiced], [Qty_ Rcd_ Not Invoiced],
       [Direct Unit Cost], [Unit Cost (LCY)], [Order No_], [Order Line No_]
FROM [{line}]
WHERE [Document No_] = 'ALCO21-00538'
ORDER BY [Line No_]
""")
print("=== lines")
for r in cur.fetchall():
    print(tuple(r))

cur.execute(f"""
SELECT [Entry No_], [Posting Date], [Document Type], [Document No_], [G_L Account No_], Amount, Description,
       [Transaction No_], Reversed, [Reversed by Entry No_], [Reversed Entry No_], [User ID]
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] = 'ALCO21-00538'
ORDER BY [Entry No_]
""")
print("=== gl")
rows = cur.fetchall()
print("n", len(rows))
for r in rows:
    print(tuple(r))

# net by account
from collections import defaultdict
net = defaultdict(float)
open_amt = defaultdict(float)
for r in rows:
    net[r[4]] += float(r[5] or 0)
    if not r[8]:
        open_amt[r[4]] += float(r[5] or 0)
print("=== net all")
for k, v in net.items():
    print(k, round(v, 2))
print("=== not reversed")
for k, v in open_amt.items():
    print(k, round(v, 2))

cur.execute(f"""
SELECT [No_], [Posting Date], [Vendor Invoice No_], [Order No_]
FROM [{BASE}$Purch_ Inv_ Header${APP}]
WHERE [No_] = 'FC21-01513' OR [Order No_] = 'PC21-00142'
""")
print("=== invoices")
for r in cur.fetchall():
    print(tuple(r))

cur.execute(f"""
SELECT [Document No_], [Line No_], [No_], Quantity, [Receipt No_], [Receipt Line No_]
FROM [{BASE}$Purch_ Inv_ Line${APP}]
WHERE [Receipt No_] = 'ALCO21-00538' OR [Document No_] = 'FC21-01513'
""")
print("=== invoice lines")
for r in cur.fetchall():
    print(tuple(r))

cn.close()
