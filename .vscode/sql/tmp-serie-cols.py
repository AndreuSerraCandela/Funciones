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

e = load_env()
cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
    f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
for t in (
    f"Menorca de Publicidad, S_A_$No_ Series Line${NS}",
    f"Menorca de Publicidad, S_A_$No_ Series Line Sales${NS}",
    f"Menorca de Publicidad, S_A_$No_ Series${NS}",
):
    print("\n==", t.split("$")[1])
    cur.execute(
        "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? ORDER BY ORDINAL_POSITION",
        t,
    )
    print(", ".join(r[0].split("$")[0] for r in cur.fetchall()))
cn.close()
