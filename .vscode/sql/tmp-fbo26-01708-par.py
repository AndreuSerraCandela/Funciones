# -*- coding: utf-8 -*-
"""Como se factura a Ibiza un recurso IB o 111080, y ficha MP de referencia."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA = "Ibiza Publicidad, S_A_"
MALLA = "Malla Publicidad"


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
    sil = f"{MALLA}$Sales Invoice Line${APP}"
    sih = f"{MALLA}$Sales Invoice Header${APP}"
    print("=== VENTAS MALLA a Ibiza con recurso IB111080 o 111080000019 ===")
    cur.execute(
        f"""
        SELECT TOP 15 RTRIM(h.[No_]), h.[Posting Date], RTRIM(l.[No_]), RTRIM(l.[Description]), l.[Amount]
        FROM {br(sih)} h
        JOIN {br(sil)} l ON l.[Document No_]=h.[No_]
        WHERE RTRIM(h.[Sell-to Customer No_])='860' AND l.[Type]=3
          AND (RTRIM(l.[No_]) LIKE 'IB111080%' OR RTRIM(l.[No_])='111080000019')
          AND h.[Posting Date]>='2025-01-01'
        ORDER BY h.[Posting Date] DESC
        """
    )
    ventas = cur.fetchall()
    for r in ventas:
        print(" | ".join("" if v is None else str(v).strip() for v in r))

    print("\n=== COMPRAS IBIZA cuya fra proveedor es una de esas ventas ===")
    if ventas:
        nos = [r[0] for r in ventas]
        pih = f"{IBIZA}$Purch_ Inv_ Header${APP}"
        pil = f"{IBIZA}$Purch_ Inv_ Line${APP}"
        ph = ",".join("?" for _ in nos)
        cur.execute(
            f"""
            SELECT RTRIM(h.[No_]), RTRIM(h.[Vendor Invoice No_]), RTRIM(l.[No_]), RTRIM(l.[Description]), l.[Amount]
            FROM {br(pih)} h
            JOIN {br(pil)} l ON l.[Document No_]=h.[No_] AND l.[Type]=3
            WHERE RTRIM(h.[Vendor Invoice No_]) IN ({ph})
            """,
            nos,
        )
        for r in cur.fetchall():
            print(" | ".join("" if v is None else str(v).strip() for v in r))

    print("\n=== FICHA MP111080000022 en Ibiza (plantilla) ===")
    rt = f"{IBIZA}$Resource${APP}"
    rx = f"{IBIZA}$Resource${APP}$ext"
    cur.execute(f"SELECT * FROM {br(rt)} WHERE RTRIM([No_])='MP111080000022'")
    base = dict(zip([d[0] for d in cur.description], cur.fetchone()))
    cur.execute(f"SELECT * FROM {br(rx)} WHERE RTRIM([No_])='MP111080000022'")
    ext = dict(zip([d[0] for d in cur.description], cur.fetchone()))
    skip = {"timestamp"}
    for k, v in list(base.items()) + list(ext.items()):
        if k.startswith("$") or k in skip:
            continue
        s = "" if v is None else str(v).strip()
        if s in ("", "0", "0E-20", "False", "1753-01-01 00:00:00"):
            continue
        print(f"  {k.split('$')[0]} = {s}")

    print("\n=== Existe MP111080000019 en Ibiza? ===")
    cur.execute(f"SELECT COUNT(*) FROM {br(rt)} WHERE RTRIM([No_])='MP111080000019'")
    print(cur.fetchone()[0])

    print("\n=== Proyecto PR26-M2570 ===")
    jt = f"{MALLA}$Job${APP}"
    jx = f"{MALLA}$Job${APP}$ext"
    emp = f"Empresa Origen${EXT}"
    porig = f"Proyecto en empresa Origen${EXT}"
    cur.execute(
        f"""
        SELECT RTRIM(j.[No_]), RTRIM(j.[Description]), RTRIM(ISNULL(x.{br(emp)},'')), RTRIM(ISNULL(x.{br(porig)},''))
        FROM {br(jt)} j LEFT JOIN {br(jx)} x ON x.[No_]=j.[No_]
        WHERE RTRIM(j.[No_])='PR26-M2570'
        """
    )
    for r in cur.fetchall():
        print(" | ".join("" if v is None else str(v).strip() for v in r))

    print("\n=== Linea compra dimensiones y qty to invoice ===")
    pl = f"{IBIZA}$Purchase Line${APP}"
    cur.execute(
        f"""
        SELECT [Qty_ to Invoice], RTRIM([Gen_ Bus_ Posting Group]), RTRIM([Gen_ Prod_ Posting Group]),
               RTRIM([VAT Prod_ Posting Group]), RTRIM([Shortcut Dimension 1 Code]),
               RTRIM([Shortcut Dimension 2 Code]), [Job No_]
        FROM {br(pl)} WHERE RTRIM([Document No_])='FBO26-01708' AND [Line No_]=10000
        """
    )
    print(cur.fetchone())
    cn.close()


if __name__ == "__main__":
    main()
