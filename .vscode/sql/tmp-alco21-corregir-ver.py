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

def q(sql, params=()):
    cur.execute(sql, params)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    return cols, rows

print("=== gl entries")
cols, rows = q(f"""
SELECT [Entry No_], [Posting Date], [Document Type], [Document No_], [G_L Account No_],
       Amount, [Debit Amount], [Credit Amount], Description, [Transaction No_],
       [Source Code], [User ID], [Dimension Set ID], [Global Dimension 1 Code], [Global Dimension 2 Code],
       [Bal_ Account Type], [Bal_ Account No_], [Prior-Year Entry], Reversed
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] IN ('ALCO21-00538', 'FC21-01513')
ORDER BY [Entry No_]
""")
for r in rows:
    print(tuple(r))

print("=== gl register around undo")
cols, rows = q(f"""
SELECT [No_], [From Entry No_], [To Entry No_], [Creation Date], [User ID], [Journal Batch Name]
FROM [{BASE}$G_L Register${APP}]
WHERE [From Entry No_] <= 1038654 AND [To Entry No_] >= 1038653
""")
for r in rows:
    print(tuple(r))

print("=== vendor ledger ALCO / FC")
try:
    cols, rows = q(f"""
    SELECT [Entry No_], [Posting Date], [Document Type], [Document No_], [Vendor No_], Amount, [Remaining Amount]
    FROM [{BASE}$Vendor Ledger Entry${APP}]
    WHERE [Document No_] IN ('ALCO21-00538', 'FC21-01513')
    """)
    print(cols)
    for r in rows:
        print(tuple(r))
except Exception as ex:
    print("vle", ex)

print("=== vat")
try:
    cols, rows = q(f"""
    SELECT [Entry No_], [Posting Date], [Document No_], Amount, Base, [Transaction No_]
    FROM [{BASE}$VAT Entry${APP}]
    WHERE [Document No_] IN ('ALCO21-00538', 'FC21-01513')
    """)
    for r in rows:
        print(tuple(r))
except Exception as ex:
    print("vat", ex)

print("=== header flags")
cols, rows = q(f"""
SELECT h.[No_], x.[Contabilizado$7a7d3479-e693-4f3d-8336-aac424523182],
       x.[Facturado$7a7d3479-e693-4f3d-8336-aac424523182]
FROM [{BASE}$Purch_ Rcpt_ Header${APP}] h
JOIN [{BASE}$Purch_ Rcpt_ Header${APP}$ext] x ON x.[No_] = h.[No_]
WHERE h.[No_] = 'ALCO21-00538'
""")
for r in rows:
    print(tuple(r))

print("=== lines")
cols, rows = q(f"""
SELECT [Line No_], [No_], Quantity, [Quantity Invoiced], [Qty_ Rcd_ Not Invoiced],
       [Direct Unit Cost], [Unit Cost (LCY)], [Line Discount _]
FROM [{BASE}$Purch_ Rcpt_ Line${APP}]
WHERE [Document No_] = 'ALCO21-00538'
""")
for r in rows:
    print(tuple(r))

print("=== accounts")
cols, rows = q(f"""
SELECT [No_], Name FROM [{BASE}$G_L Account${APP}]
WHERE [No_] IN ('600000038', '600000001', '400900001')
""")
for r in rows:
    print(tuple(r))

cn.close()
