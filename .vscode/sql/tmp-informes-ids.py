# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

# credentials stay in Informespy .env; do not print them
ENV = Path(r"C:\Users\Andres\Source\Python\Informespy\.env")
vals = {}
for raw in ENV.read_text(encoding="utf-8").splitlines():
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        continue
    k, v = line.split("=", 1)
    vals[k.strip()] = v.strip().strip("'")

cn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    f"SERVER={vals['MSSQL_SERVER']};DATABASE={vals['MSSQL_DATABASE']};"
    f"UID={vals['MSSQL_USER']};PWD={vals['MSSQL_PASSWORD']};TrustServerCertificate=yes;",
    timeout=60)
cur = cn.cursor()
cur.execute("SELECT MAX(id), COUNT(*) FROM report_definitions")
print("max/count", cur.fetchone())
cur.execute("SELECT TOP 15 id, name, enabled FROM report_definitions ORDER BY id DESC")
for r in cur.fetchall():
    print(r[0], r[1], r[2])
cn.close()
