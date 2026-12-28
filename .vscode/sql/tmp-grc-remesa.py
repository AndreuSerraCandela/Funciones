# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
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
shx = f"{GRE}$Sales Header${APP}$ext"
cur.execute(
    f"SELECT [Remesa sin factura${EXT}] FROM {br(shx)} WHERE RTRIM([No_])='GRC26-00735' AND [Document Type]=1"
)
print("remesa", cur.fetchone()[0])
# terminos
cur.execute(
    f"SELECT RTRIM([Payment Terms Code]) FROM {br(GRE + '$Sales Header$' + APP)} WHERE RTRIM([No_])='GRC26-00735'"
)
print("payment", cur.fetchone())
cn.close()
