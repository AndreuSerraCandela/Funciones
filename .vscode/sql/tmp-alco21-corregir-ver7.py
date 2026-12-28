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
SELECT [Entry No_], [Posting Date], [Document No_], Amount, [Dimension Set ID], [Source No_], Description
FROM [{BASE}$G_L Entry${APP}]
WHERE [G_L Account No_] = '400900001'
  AND [Source No_] = '400000831'
  AND [Posting Date] >= '2021-10-01' AND [Posting Date] < '2022-02-01'
  AND ABS(Amount) IN (20.45, 26.22, 46.67, 280, 300.45, 326.67)
ORDER BY [Posting Date], [Entry No_]
""")
print("fpr proveedor")
for r in cur.fetchall():
    print(r)

cur.execute(f"""
SELECT l.[Document No_], l.[Line No_], l.[No_], l.Quantity, l.[Quantity Invoiced], l.[Qty_ Rcd_ Not Invoiced], l.[Direct Unit Cost]
FROM [{BASE}$Purch_ Rcpt_ Line${APP}] l
WHERE l.[Buy-from Vendor No_] = '400000831'
  AND l.[No_] IN ('109100012600MA', '109000630034')
  AND l.[Posting Date] >= '2021-10-01' AND l.[Posting Date] < '2022-02-01'
ORDER BY l.[Document No_], l.[Line No_]
""")
print("albaranes")
for r in cur.fetchall():
    print(r)
cn.close()
