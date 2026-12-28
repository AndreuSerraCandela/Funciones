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
SELECT [Entry No_], [G_L Account No_], Amount, [Posting Date], [Document No_], [Dimension Set ID], [Transaction No_]
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] = 'FC21-01513'
  AND [G_L Account No_] IN ('400900001', '600000038', '600000001', '400000831')
ORDER BY [Entry No_]
""")
print("factura cuentas")
for r in cur.fetchall():
    print(r)

cur.execute(f"""
SELECT [G_L Account No_], SUM(Amount)
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] = 'FC21-01513'
GROUP BY [G_L Account No_]
ORDER BY [G_L Account No_]
""")
print("factura neto")
for r in cur.fetchall():
    print(r)

cur.execute(f"""
SELECT h.[No_], h.[Posting Date], h.[Buy-from Vendor No_], h.[Vendor Invoice No_]
FROM [{BASE}$Purch_ Inv_ Header${APP}] h
WHERE h.[No_] = 'FC21-01513'
""")
print("cab", cur.fetchall())

cur.execute(f"""
SELECT [Line No_], [No_], Quantity, [Direct Unit Cost], [Line Amount], [Receipt No_], [Receipt Line No_]
FROM [{BASE}$Purch_ Inv_ Line${APP}]
WHERE [Document No_] = 'FC21-01513'
""")
print("lineas factura")
for r in cur.fetchall():
    print(r)
cn.close()
