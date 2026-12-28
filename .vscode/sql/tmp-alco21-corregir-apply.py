# -*- coding: utf-8 -*-
from pathlib import Path
from decimal import Decimal
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MALLA = "7a7d3479-e693-4f3d-8336-aac424523182"
BASE = "Grepsa"
PEND = Decimal("26.22")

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
    timeout=60,
    autocommit=False)
cur = cn.cursor()

cur.execute(f"""
SELECT [Entry No_], [G_L Account No_], Amount, [Credit Amount], [Debit Amount], [Dimension Set ID]
FROM [{BASE}$G_L Entry${APP}]
WHERE [Entry No_] IN (1038653, 1038654)
ORDER BY [Entry No_]
""")
before = cur.fetchall()
print("before", before)
if len(before) != 2:
    raise SystemExit("movimientos no encontrados")
if before[0][1] != "600000001" or Decimal(before[0][2]) != Decimal("-326.67"):
    raise SystemExit("el movimiento de gasto ya no es el esperado")
if before[1][1] != "400900001" or Decimal(before[1][2]) != Decimal("326.67"):
    raise SystemExit("el movimiento de FPR ya no es el esperado")

cur.execute(f"""
UPDATE [{BASE}$G_L Entry${APP}]
SET [G_L Account No_] = '600000038',
    Amount = ?,
    [Credit Amount] = ?,
    [Debit Amount] = 0,
    [Source Currency Amount] = ?,
    [Dimension Set ID] = 2206,
    [Last Modified DateTime] = GETUTCDATE()
WHERE [Entry No_] = 1038653
  AND [Document No_] = 'ALCO21-00538'
  AND [G_L Account No_] = '600000001'
  AND Amount = -326.67
""", (-PEND, PEND, -PEND))
if cur.rowcount != 1:
    cn.rollback()
    raise SystemExit(f"gasto rowcount {cur.rowcount}")

cur.execute(f"""
UPDATE [{BASE}$G_L Entry${APP}$ext]
SET [Global Dimension 4 Code${MALLA}] = '0001',
    [Global Dimension 5 Code${MALLA}] = '2600'
WHERE [Entry No_] = 1038653
""")
if cur.rowcount != 1:
    cn.rollback()
    raise SystemExit(f"ext gasto rowcount {cur.rowcount}")

cur.execute(f"""
UPDATE [{BASE}$G_L Entry${APP}]
SET Amount = ?,
    [Debit Amount] = ?,
    [Credit Amount] = 0,
    [Last Modified DateTime] = GETUTCDATE()
WHERE [Entry No_] = 1038654
  AND [Document No_] = 'ALCO21-00538'
  AND [G_L Account No_] = '400900001'
  AND Amount = 326.67
""", (PEND, PEND))
if cur.rowcount != 1:
    cn.rollback()
    raise SystemExit(f"fpr rowcount {cur.rowcount}")

cn.commit()

cur.execute(f"""
SELECT [Entry No_], [G_L Account No_], Amount, [Debit Amount], [Credit Amount], [Dimension Set ID], [Source Currency Amount]
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] = 'ALCO21-00538'
ORDER BY [Entry No_]
""")
print("after entries")
for r in cur.fetchall():
    print(r)

cur.execute(f"""
SELECT [G_L Account No_], SUM(Amount)
FROM [{BASE}$G_L Entry${APP}]
WHERE [Document No_] = 'ALCO21-00538'
GROUP BY [G_L Account No_]
ORDER BY [G_L Account No_]
""")
print("net albaran", cur.fetchall())

cur.execute(f"""
SELECT [Entry No_], [Global Dimension 3 Code${MALLA}], [Global Dimension 4 Code${MALLA}], [Global Dimension 5 Code${MALLA}]
FROM [{BASE}$G_L Entry${APP}$ext]
WHERE [Entry No_] IN (1038653, 1038654)
ORDER BY [Entry No_]
""")
print("ext", cur.fetchall())
cn.close()
print("ok")
