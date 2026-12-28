# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GRE = "Grepsa"
MEN = "Menorca de Publicidad, S_A_"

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
sh = f"{GRE}$Sales Header${APP}"
sl = f"{GRE}$Sales Line${APP}"
cur.execute(
    f"""
    SELECT RTRIM([No_]), [Posting Date], [$systemCreatedAt], RTRIM([Sell-to Customer Name]),
           RTRIM([Posting Description])
    FROM {br(sh)} WHERE RTRIM([No_])='GRV27-00079' AND [Document Type]=2
    """
)
print("CAB", cur.fetchone())
cur.execute(
    f"SELECT COUNT(*), SUM([Line Amount]) FROM {br(sl)} WHERE RTRIM([Document No_])='GRV27-00079' AND [Document Type]=2"
)
print("LINEAS", cur.fetchone())
cur.execute(
    f"""
    SELECT [Line No_], [Type], RTRIM([No_]), [Quantity], [Line Amount]
    FROM {br(sl)} WHERE RTRIM([Document No_])='GRV27-00079' AND [Document Type]=2 AND [Type]<>0
    ORDER BY [Line No_]
    """
)
for r in cur.fetchall():
    print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

shm = f"{MEN}$Sales Header${APP}"
cur.execute(
    f"""
    SELECT RTRIM([No_]), [Posting Date], [$systemCreatedAt], RTRIM([Your Reference])
    FROM {br(shm)}
    WHERE [Document Type]=2 AND RTRIM([No_]) LIKE 'ME27%'
    ORDER BY [No_]
    """
)
print("ME27")
for r in cur.fetchall():
    print(" ", " | ".join("" if v is None else str(v).strip() for v in r))
cn.close()
