# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
NS = "f3552374-a1f2-4356-848e-196002525837"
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
t = f"{MEN}$No_ Series Line${NS}"
cur.execute(
    f"""
    SELECT [Line No_], LEN([Last No_ Used]), LEN(RTRIM([Last No_ Used])),
           CONVERT(varchar(80), CAST([Last No_ Used] AS varbinary(40)), 1),
           LEN([Starting No_]), CONVERT(varchar(80), CAST([Starting No_] AS varbinary(40)), 1)
    FROM {br(t)}
    WHERE RTRIM([Series Code])='V-FAC' AND [Line No_] IN (330000,350000,360000)
    """
)
for r in cur.fetchall():
    print(r)
cn.close()
