# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
GRE = "Grepsa"
DOC = "GRV27-00080"

def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env

def q(n):
    return "[" + n.replace("]", "]]") + "]"

e = load_env()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
    f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
sh = f"{GRE}$Sales Header${APP}"
sl = f"{GRE}$Sales Line${APP}"
cur.execute(
    f"""
    SELECT RTRIM([No_]), [Status], RTRIM([Posting No_]), RTRIM([Last Posting No_]),
           RTRIM([Prepayment No_]), RTRIM([Last Prepayment No_]), RTRIM([Posting Description])
    FROM {q(sh)} WHERE RTRIM([No_])=? 
    """,
    DOC,
)
print("CAB", cur.fetchall())
cur.execute(
    f"""
    SELECT [Type], COUNT(*), SUM([Line Amount]), MIN(RTRIM([No_])), MIN(RTRIM([Description]))
    FROM {q(sl)} WHERE RTRIM([Document No_])=?
    GROUP BY [Type]
    """,
    DOC,
)
print("LINEAS")
for r in cur.fetchall():
    print(" ", r)
cle = f"{GRE}$Cust_ Ledger Entry${APP}"
cur.execute(f"SELECT COUNT(*) FROM {q(cle)} WHERE RTRIM([Document No_])=?", DOC)
print("MOV CLI", cur.fetchone()[0])
cur.execute(
    f"""
    SELECT [Status], RTRIM([Prepayment No_]), RTRIM([Last Prepayment No_]),
           SUM(l.[Prepmt_ Line Amount]), SUM(l.[Prepmt_ Amt_ Inv_]), SUM(l.[Prepmt Amt to Deduct]), SUM(l.[Prepmt Amt Deducted])
    FROM {q(sh)} h
    JOIN {q(sl)} l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
    WHERE RTRIM(h.[No_])='GRC26-00735' AND h.[Document Type]=1
    GROUP BY h.[Status], h.[Prepayment No_], h.[Last Prepayment No_]
    """
)
print("PEDIDO", cur.fetchone())
cn.close()
