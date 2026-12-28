# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
MALLA = "7a7d3479-e693-4f3d-8336-aac424523182"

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
cur.execute(f"""
SELECT [User ID],
       [Comercial${MALLA}],
       [Cliente${MALLA}],
       [Tipo Informe${MALLA}],
       [Precios${MALLA}]
FROM [Malla Publicidad$User Setup$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
WHERE [Cliente${MALLA}] LIKE '%Wozzo%'
   OR [User ID] LIKE '%ANDREU%'
   OR [User ID] LIKE '%JULIAN%'
""")
for r in cur.fetchall():
    print(r)
cn.close()
