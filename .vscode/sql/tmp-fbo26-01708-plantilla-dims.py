# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
IBIZA = "Ibiza Publicidad, S_A_"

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
t = f"{IBIZA}$Default Dimension${APP}"
cur.execute(
    f"SELECT RTRIM([Dimension Code]), RTRIM([Dimension Value Code]) FROM {br(t)} WHERE [Table ID]=156 AND RTRIM([No_])='MP111080000022'"
)
print("dims plantilla")
for r in cur.fetchall():
    print(" ", r[0], r[1])
rt = f"{IBIZA}$Resource${APP}"
cur.execute(f"SELECT RTRIM([Gen_ Prod_ Posting Group]), RTRIM([VAT Prod_ Posting Group]), [Type], RTRIM([Vendor No_]) FROM {br(rt)} WHERE RTRIM([No_])='111080000019'")
print("local ibiza", cur.fetchone())
cn.close()
