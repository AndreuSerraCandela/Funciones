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
js = f"{GRE}$Jobs Setup${APP}$ext"
cur.execute(f"SELECT [Crear Factura Interempresas${EXT}] FROM {br(js)}")
print("interempresas", cur.fetchone()[0])
sle = f"{GRE}$Sales Line${APP}$ext"
emp = f"Empresa Compra${EXT}"
cur.execute(
    f"""
    SELECT RTRIM(ISNULL({br(emp)},'')), COUNT(*)
    FROM {br(sle)}
    WHERE RTRIM([Document No_])='GRV27-00079' AND [Document Type]=2
    GROUP BY RTRIM(ISNULL({br(emp)},''))
    """
)
print("empresa compra en el borrador")
for r in cur.fetchall():
    print(" ", r[0], r[1])
cn.close()
