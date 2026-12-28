# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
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
sh = f"{GRE}$Sales Header${APP}"
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=?", sx)
xmap = {}
for (c,) in cur.fetchall():
    xmap[c.split("$")[0]] = c

def xc(name):
    return q(xmap[name])

cur.execute(
    f"""
    SELECT h.[Status], h.[Prepayment _],
           RTRIM(x.{xc('Cód_ términos prepago')}),
           RTRIM(x.{xc('Cód_ términos facturacion')}),
           x.{xc('Creada facturación Prepago')},
           x.{xc('Creada su facturación')},
           x.{xc('Fecha inicial proyecto')},
           x.{xc('Fecha fin proyecto')},
           x.{xc('Fecha registro prepago')},
           h.[Posting Date]
    FROM {q(sh)} h
    JOIN {q(sx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
    WHERE RTRIM(h.[No_])='GRC26-00735' AND h.[Document Type]=1
    """
)
print("CONTRATO", cur.fetchone())
cur.execute(
    f"""
    SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Posting Description]),
           x.{xc('Factura prepago')}, x.{xc('Prepago Nuevo')}
    FROM {q(sh)} h
    JOIN {q(sx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
    WHERE h.[Document Type]=2 AND RTRIM(x.{xc('Nº Contrato')})='GRC26-00735'
    """
)
print("BORRADORES", cur.fetchall() or "ninguno")
cn.close()
