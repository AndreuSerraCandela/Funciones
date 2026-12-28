# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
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
for table, extra in (
    (f"{MEN}$Sales Header${APP}", "[Document Type], "),
    (f"{MEN}$Sales Invoice Header${APP}", ""),
):
    cur.execute(
        f"""
        SELECT TOP 5 {extra}RTRIM([No_])
        FROM {br(table)}
        WHERE RTRIM([No_]) LIKE 'ME47%' OR RTRIM([No_]) LIKE 'ME4728%' OR RTRIM([No_]) = 'ME47287'
        ORDER BY [No_] DESC
        """
    )
    print(table.split("$")[1], cur.fetchall())
cn.close()
