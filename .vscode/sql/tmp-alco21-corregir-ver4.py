# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MALLA = "7a7d3479-e693-4f3d-8336-aac424523182"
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
SELECT [Shortcut Dimension 3 Code], [Shortcut Dimension 4 Code], [Shortcut Dimension 5 Code],
       [Shortcut Dimension 6 Code], [Shortcut Dimension 7 Code], [Shortcut Dimension 8 Code]
FROM [{BASE}$General Ledger Setup${APP}]
""")
print("gl setup", cur.fetchall())

cur.execute(f"""
SELECT [Entry No_], [Global Dimension 3 Code${MALLA}], [Global Dimension 4 Code${MALLA}],
       [Global Dimension 5 Code${MALLA}], [Importe a Conciliar${MALLA}], [Pendiente${MALLA}]
FROM [{BASE}$G_L Entry${APP}$ext]
WHERE [Entry No_] IN (758910, 758911, 758913, 1038653, 1038654)
ORDER BY [Entry No_]
""")
for r in cur.fetchall():
    print(r)

cur.execute(f"""
SELECT [Line No_], [No_], Quantity, [Quantity Invoiced], [Qty_ Rcd_ Not Invoiced], [Direct Unit Cost], [Contabilizado]
FROM [{BASE}$Purch_ Rcpt_ Line${APP}] l
JOIN [{BASE}$Purch_ Rcpt_ Header${APP}] h ON h.[No_] = l.[Document No_]
WHERE l.[Document No_] = 'ALCO21-00538'
""")
print("rcpt")
for r in cur.fetchall():
    print(r)
cn.close()
