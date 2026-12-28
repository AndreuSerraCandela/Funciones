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
term = f"{GRE}$Términos facturación${EXT}"
plaz = f"{GRE}$Plazos de facturación${EXT}"
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? ORDER BY ORDINAL_POSITION", term)
tcols = [r[0] for r in cur.fetchall()]
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? ORDER BY ORDINAL_POSITION", plaz)
pcols = [r[0] for r in cur.fetchall()]
print("TERM", [c.split("$")[0] for c in tcols])
print("PLAZ", [repr(c.split("$")[0]) for c in pcols])

cur.execute(f"SELECT {q(tcols[1])}, {q(tcols[2])}, {q(tcols[8])}, {q(tcols[9])} FROM {q(term)} WHERE {q(tcols[1])} IN ('1X365D','4X30D')")
print("TERMINOS")
for r in cur.fetchall():
    print(" ", r)

cur.execute(
    f"SELECT {q(pcols[1])}, {q(pcols[2])}, {q(pcols[3])}, {q(pcols[4])} FROM {q(plaz)} WHERE {q(pcols[1])} IN ('1X365D','4X30D') ORDER BY 1, 2"
)
print("PLAZOS")
for r in cur.fetchall():
    print(" ", r)

sx = f"{GRE}$Sales Header${APP}$ext"
sh = f"{GRE}$Sales Header${APP}"
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=?", sx)
xmap = {c.split("$")[0]: c for (c,) in cur.fetchall()}
def xc(name):
    return q(xmap[name])

cur.execute(
    f"""
    SELECT h.[Status], h.[Prepayment _],
           RTRIM(x.{xc('Cód. términos prepago')}),
           RTRIM(x.{xc('Cód. términos facturacion')}),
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
print("BORRADORES")
rows = cur.fetchall()
print(" ", rows or "ninguno")

sr = f"{GRE}$Sales & Receivables Setup${APP}"
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? AND COLUMN_NAME LIKE '%Activar Prepago%'", sr)
col = cur.fetchone()[0]
cur.execute(f"SELECT {q(col)} FROM {q(sr)}")
print("ACTIVAR", cur.fetchone())

# reparto de lineas
sl = f"{GRE}$Sales Line${APP}"
cur.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME=? AND COLUMN_NAME LIKE 'Reparto%'", sl)
rc = cur.fetchone()
print("REPARTO COL", rc[0].split("$")[0] if rc else None)
if rc:
    cur.execute(
        f"SELECT {q(rc[0])}, COUNT(*), SUM([Line Amount]) FROM {q(sl)} WHERE [Document Type]=1 AND RTRIM([Document No_])='GRC26-00735' GROUP BY {q(rc[0])}"
    )
    print("REPARTOS")
    for r in cur.fetchall():
        print(" ", r)
cn.close()
