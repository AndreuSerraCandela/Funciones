# -*- coding: utf-8 -*-
"""Qué se creó hoy para el contrato DAMM y si la serie de Menorca choca."""
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GRE = "Grepsa"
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
    timeout=90)
cur = cn.cursor()
ini = f"Facturacion Iniciada${EXT}"
shx = f"{GRE}$Sales Header${APP}$ext"
cur.execute(f"SELECT {br(ini)} FROM {br(shx)} WHERE RTRIM([No_])='GRC26-00735' AND [Document Type]=1")
print("facturacion iniciada", cur.fetchone()[0])

# compras grepsa de hoy del proyecto
ph = f"{GRE}$Purchase Header${APP}"
phx = f"{GRE}$Purchase Header${APP}$ext"
npro = f"Nº Proyecto${EXT}"
cur.execute(
    f"""
    SELECT RTRIM(h.[No_]), h.[Document Type], h.[$systemCreatedAt], RTRIM(ISNULL(x.{br(npro)},''))
    FROM {br(ph)} h
    LEFT JOIN {br(phx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
    WHERE h.[$systemCreatedAt] >= CONVERT(datetime2, '20261217', 112)
      AND (RTRIM(ISNULL(x.{br(npro)},''))='PR26-G0881' OR RTRIM(h.[Your Reference]) LIKE '%G0881%')
    """
)
print("COMPRAS HOY")
for r in cur.fetchall():
    print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

# ventas otras empresas creadas hoy 10:40-11:00
for co in (MEN, "Ibiza Publicidad, S_A_", "Malla Publicidad"):
    t = f"{co}$Sales Header${APP}"
    cur.execute(
        f"""
        SELECT TOP 15 RTRIM([No_]), [Document Type], [Posting Date], [$systemCreatedAt], RTRIM([Your Reference])
        FROM {br(t)}
        WHERE [$systemCreatedAt] >= CONVERT(datetime2, '20261217', 112)
          AND [$systemCreatedAt] < DATEADD(hour, 12, CONVERT(datetime2, '20261217', 112))
          AND [Document Type]=2
        ORDER BY [$systemCreatedAt]
        """
    )
    rows = cur.fetchall()
    print(co, "borradores 9-11:30", len(rows))
    for r in rows:
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))
cn.close()
