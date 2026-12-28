# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")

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
mid = "49BA44CA-34AB-4DA1-8D4D-30B32254EFDF"
outb = "Malla Publicidad$Email Outbox$63ca2fa4-4f03-4f2b-a480-172fef340d3f"
recp = "Malla Publicidad$Email Recipient$63ca2fa4-4f03-4f2b-a480-172fef340d3f"
cur.execute(f"SELECT [External Id], Status, Connector, [Account Id] FROM [{outb}] WHERE [Message Id] = ?", mid)
print("outbox", cur.fetchone())
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = ? ORDER BY ORDINAL_POSITION", recp)
print("recipient cols", [r[0] for r in cur.fetchall()])
cur.execute(f"SELECT [Email Address], [Recipient Type] FROM [{recp}] WHERE [Email Message Id] = ?", mid)
print("recipients", cur.fetchall())
cn.close()
