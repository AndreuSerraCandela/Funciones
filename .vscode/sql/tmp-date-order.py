# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
NS = "f3552374-a1f2-4356-848e-196002525837"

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
for co in ("Grepsa", "Menorca de Publicidad, S_A_", "Malla Publicidad", "Ibiza Publicidad, S_A_"):
    t = f"{co}$No_ Series${NS}"
    cur.execute(
        f"SELECT '{co}', RTRIM([Code]), [Date Order] FROM {br(t)} WHERE RTRIM([Code]) IN ('V-FAC','V-FAC+')"
    )
    for r in cur.fetchall():
        print(" | ".join(str(v).strip() for v in r))
cn.close()
