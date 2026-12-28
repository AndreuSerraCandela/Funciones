# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
GRE = "Grepsa"

def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env

def br(n):
    return "[" + n.replace("]", "]]") + "]"

e = load_env()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
    f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
sl = f"{GRE}$Sales Line${APP}"
cur.execute(
    "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? AND COLUMN_NAME LIKE '%Prep%' ORDER BY COLUMN_NAME",
    sl,
)
cols = [r[0] for r in cur.fetchall()]
print("COLS")
for c in cols:
    print(" ", c.split("$")[0])

# sums
sel = ", ".join(f"SUM({br(c)})" for c in cols if "Amount" in c or c.startswith("Prepayment"))
cur.execute(
    f"""
    SELECT COUNT(*),
           SUM(CASE WHEN {br(cols[0])}<>0 THEN 1 ELSE 0 END)
    FROM {br(sl)}
    WHERE RTRIM([Document No_])='GRC26-00735' AND [Document Type]=1 AND [Type]<>0
    """
)
print("count", cur.fetchone())

# print a few numeric prep columns for first resource line and totals
want = [c for c in cols if any(x in c for x in ("Line Amount", "Amt_ Inv", "Amt_ Incl", "Prepayment %", "Amt to Deduct", "Amt Deducted"))]
print("WANT", [c.split("$")[0] for c in want])
sums = ", ".join(f"SUM({br(c)})" for c in want)
cur.execute(
    f"SELECT {sums} FROM {br(sl)} WHERE RTRIM([Document No_])='GRC26-00735' AND [Document Type]=1 AND [Type]<>0"
)
print("SUMAS", cur.fetchone())
cur.execute(
    f"""
    SELECT TOP 3 [Line No_], {", ".join(br(c) for c in want)}
    FROM {br(sl)}
    WHERE RTRIM([Document No_])='GRC26-00735' AND [Document Type]=1 AND [Type]<>0
    ORDER BY [Line No_]
    """
)
for r in cur.fetchall():
    print(" ", " | ".join(str(v).strip() for v in r))

# header prepayment no
sh = f"{GRE}$Sales Header${APP}"
cur.execute(
    f"""
    SELECT RTRIM([Prepayment No_]), RTRIM([Last Prepayment No_]), RTRIM([Prepmt_ Posting Description]),
           [Compress Prepayment], [Status]
    FROM {br(sh)} WHERE RTRIM([No_])='GRC26-00735' AND [Document Type]=1
    """
)
print("NOS", cur.fetchone())
cn.close()
