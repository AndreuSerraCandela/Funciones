# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
env = {}
for raw in ENV.read_text(encoding="utf-8").splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    env[k.strip()] = v.strip()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
    f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60,
)
cur = cn.cursor()
IBIZA = "Ibiza Publicidad, S_A_"
t = f"[{IBIZA}$Purchase Header${APP}]"
cur.execute(
    f"SELECT RTRIM([No_]), [Posting Date], RTRIM([Vendor Invoice No_]), RTRIM([Posting No_]) FROM {t} "
    "WHERE [Document Type]=2 AND [No_] BETWEEN 'FBO26-01669' AND 'FBO26-01692' ORDER BY [No_]"
)
found = []
for row in cur.fetchall():
    found.append(row[0])
    print("|".join("" if v is None else str(v) for v in row))
want = [f"FBO26-{n:05d}" for n in range(1669, 1693)]
print("FALTAN BORRADOR", [w for w in want if w not in found])

pih = f"[{IBIZA}$Purch_ Inv_ Header${APP}]"
cur.execute(
    f"SELECT RTRIM([No_]), [Posting Date], RTRIM([Vendor Invoice No_]), RTRIM([Pre-Assigned No_]) FROM {pih} "
    "WHERE RTRIM([Pre-Assigned No_]) BETWEEN 'FBO26-01669' AND 'FBO26-01692' "
    "   OR RTRIM([Vendor Invoice No_]) IN ('EX26-M8409','EX26-M8410') "
    "ORDER BY [No_]"
)
print("--- REGISTRADAS ---")
for row in cur.fetchall():
    print("|".join("" if v is None else str(v) for v in row))
