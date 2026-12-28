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

def q(n):
    return "[" + n.replace("]", "]]") + "]"

e = load_env()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
    f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
sx = f"{GRE}$Sales Header${APP}$ext"
cur.execute(
    "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? AND (COLUMN_NAME LIKE '%prepago%' OR COLUMN_NAME LIKE '%Prepago%' OR COLUMN_NAME LIKE '%términos%' OR COLUMN_NAME LIKE '%terminos%' OR COLUMN_NAME LIKE '%Fecha inicial%' OR COLUMN_NAME LIKE '%Fecha fin%' OR COLUMN_NAME LIKE '%Creada%')",
    sx,
)
print("COLS")
for r in cur.fetchall():
    print(" ", r[0].split("$")[0])

term = f"{GRE}$Términos facturación${EXT}"
plaz = f"{GRE}$Plazos de facturación${EXT}"
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? ORDER BY ORDINAL_POSITION", term)
print("TERM COLS")
for r in cur.fetchall():
    print(" ", r[0].split("$")[0])
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? ORDER BY ORDINAL_POSITION", plaz)
print("PLAZ COLS")
for r in cur.fetchall():
    print(" ", r[0].split("$")[0])
cn.close()
