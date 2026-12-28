# -*- coding: utf-8 -*-
"""Contratos y líneas a precio 0 en las empresas del proyecto DAMM 2027."""
from pathlib import Path
import pyodbc
ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"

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
porig = f"Proyecto en empresa Origen${EXT}"
emp = f"Empresa Origen${EXT}"
npro = f"Nº Proyecto${EXT}"
for co in ("Menorca de Publicidad, S_A_", "Ibiza Publicidad, S_A_", "Malla Publicidad"):
    jt = f"{co}$Job${APP}"
    jx = f"{co}$Job${APP}$ext"
    cur.execute(
        f"""
        SELECT RTRIM(j.[No_]), RTRIM(j.[Description])
        FROM {br(jt)} j JOIN {br(jx)} x ON x.[No_]=j.[No_]
        WHERE RTRIM(x.{br(porig)})='PR26-G0881' AND RTRIM(x.{br(emp)})='Grepsa'
        """
    )
    jobs = [(str(r[0]).strip(), str(r[1]).strip()) for r in cur.fetchall()]
    print("\n", co, "proyectos", jobs)
    if not jobs:
        continue
    sh = f"{co}$Sales Header${APP}"
    shx = f"{co}$Sales Header${APP}$ext"
    pl = f"{co}$Job Planning Line${APP}"
    sl = f"{co}$Sales Line${APP}"
    for job, desc in jobs:
        cur.execute(
            f"""
            SELECT h.[Document Type], RTRIM(h.[No_]), h.[Status]
            FROM {br(sh)} h
            JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
            WHERE RTRIM(x.{br(npro)})=?
            """,
            job,
        )
        print("  docs", [(r[0], str(r[1]).strip(), r[2]) for r in cur.fetchall()])
        cur.execute(
            f"""
            SELECT [Line No_], RTRIM([No_]), [Unit Price], [Unit Cost]
            FROM {br(pl)}
            WHERE RTRIM([Job No_])=? AND [Type]=3 AND ([Unit Price]=0 OR [Unit Cost]=0)
            """,
            job,
        )
        rows = cur.fetchall()
        print("  planning precio o coste 0", len(rows))
        for r in rows[:12]:
            print("   ", " | ".join(str(v).strip() for v in r))
cn.close()
