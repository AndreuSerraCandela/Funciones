# -*- coding: utf-8 -*-
"""Proyecto y contrato de Menorca ligados a PR26-G0881, y series de pedido/compra."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
NS = "f3552374-a1f2-4356-848e-196002525837"
MEN = "Menorca de Publicidad, S_A_"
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


def br(n):
    return "[" + n.replace("]", "]]") + "]"


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    porig = f"Proyecto en empresa Origen${EXT}"
    emp = f"Empresa Origen${EXT}"
    npro = f"Nº Proyecto${EXT}"
    jt = f"{MEN}$Job${APP}"
    jx = f"{MEN}$Job${APP}$ext"
    cur.execute(
        f"""
        SELECT RTRIM(j.[No_]), RTRIM(j.[Description]), RTRIM(ISNULL(x.{br(emp)},'')), RTRIM(ISNULL(x.{br(porig)},''))
        FROM {br(jt)} j
        LEFT JOIN {br(jx)} x ON x.[No_]=j.[No_]
        WHERE RTRIM(ISNULL(x.{br(porig)},''))='PR26-G0881'
           OR RTRIM(j.[Description]) LIKE '%DAMM%'
        """
    )
    print("PROYECTOS MENORCA")
    jobs = []
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))
        if r[3] and str(r[3]).strip() == "PR26-G0881":
            jobs.append(str(r[0]).strip())

    sh = f"{MEN}$Sales Header${APP}"
    shx = f"{MEN}$Sales Header${APP}$ext"
    if jobs:
        ph = ",".join("?" * len(jobs))
        cur.execute(
            f"""
            SELECT h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Sell-to Customer Name]), h.[Posting Date],
                   RTRIM(ISNULL(x.{br(npro)},''))
            FROM {br(sh)} h
            LEFT JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
            WHERE RTRIM(ISNULL(x.{br(npro)},'')) IN ({ph})
            ORDER BY h.[Document Type], h.[No_]
            """,
            jobs,
        )
        print("DOCUMENTOS de esos proyectos")
        for r in cur.fetchall():
            print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    # series de compras de Grepsa (la que usa al crear la compra interempresa)
    su = f"{GRE}$Purchases & Payables Setup${APP}"
    cur.execute(
        f"SELECT RTRIM([Invoice Nos_]), RTRIM([Posted Invoice Nos_]), RTRIM([Order Nos_]) FROM {br(su)}"
    )
    print("COMPRAS GREPSA setup", cur.fetchone())
    inv, posted, order = None, None, None
    cur.execute(
        f"SELECT RTRIM([Invoice Nos_]), RTRIM([Posted Invoice Nos_]), RTRIM([Order Nos_]) FROM {br(su)}"
    )
    row = cur.fetchone()
    codes = [str(v).strip() for v in row]
    ns = f"{GRE}$No_ Series Line${NS}"
    ph = ",".join("?" * len(codes))
    cur.execute(
        f"""
        SELECT RTRIM([Series Code]), [Line No_], [Starting Date], RTRIM([Starting No_]),
               RTRIM([Last No_ Used]), [Open], [Last Date Used]
        FROM {br(ns)}
        WHERE RTRIM([Series Code]) IN ({ph}) AND [Starting Date] >= '2025-01-01'
        ORDER BY [Series Code], [Starting Date]
        """,
        codes,
    )
    print("SERIES COMPRA GREPSA")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    # serie pedidos Menorca
    su = f"{MEN}$Sales & Receivables Setup${APP}"
    cur.execute(f"SELECT RTRIM([Order Nos_]), RTRIM([Invoice Nos_]) FROM {br(su)}")
    print("VENTA MENORCA", cur.fetchone())

    # ultimos 8 borradores Menorca con fecha de creacion si existe
    cur.execute(
        f"""
        SELECT TOP 8 RTRIM([No_]), [Posting Date], [$systemCreatedAt]
        FROM {br(sh)}
        WHERE [Document Type]=2 AND RTRIM([No_]) LIKE 'ME26%'
        ORDER BY [No_] DESC
        """
    )
    print("ULTIMOS ME26")
    for r in cur.fetchall():
        print(" ", r[0].strip(), r[1], r[2])

    # huecos al final de ME26: los 15 numeros anteriores a ME261124 que no existen
    cur.execute(
        f"""
        SELECT RTRIM([No_]) FROM {br(sh)}
        WHERE [Document Type]=2 AND RTRIM([No_]) >= 'ME261100' AND RTRIM([No_]) <= 'ME261124'
        ORDER BY [No_]
        """
    )
    have = {str(r[0]).strip() for r in cur.fetchall()}
    missing = [f"ME2611{n:02d}" for n in range(0, 25) if f"ME2611{n:02d}" not in have]
    # ME261100 to ME261124 is ME2611 + 00-24 but 100-124 is not 00-24. Fix:
    missing = []
    for n in range(261100, 261125):
        num = f"ME{n}"
        if num not in have:
            missing.append(num)
    print("faltan entre ME261100 y ME261124:", missing)
    print("existen", len(have))
    cn.close()


if __name__ == "__main__":
    main()
