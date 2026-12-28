# -*- coding: utf-8 -*-
"""Estado tras el borrado y detalle del descuadre MHC26-00384."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
IBIZA = "Ibiza Publicidad, S_A_"
MENORCA = "Menorca de Publicidad, S_A_"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name: str) -> str:
    return "[" + name.replace("]", "]]") + "]"


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    cto = f"Nº Contrato${EXT}"
    sh = f"{MALLA}$Sales Header${APP}"
    she = f"{MALLA}$Sales Header${APP}$ext"
    sl = f"{MALLA}$Sales Line${APP}"
    print("=== Borradores venta que quedan MPC26-01595 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date],
               (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2))) FROM {br(sl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
        FROM {br(sh)} h
        JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(e.{br(cto)})='MPC26-01595'
        ORDER BY h.[Posting Date], h.[No_]
        """
    )
    rows = cur.fetchall()
    total = 0
    for r in rows:
        total += float(r[2] or 0)
        print(r[0], str(r[1])[:10], r[2])
    print("borradores", len(rows), "suma", total)

    sih = f"{MALLA}$Sales Invoice Header${APP}"
    sihx = f"{MALLA}$Sales Invoice Header${APP}$ext"
    sil = f"{MALLA}$Sales Invoice Line${APP}"
    print("=== Registradas venta ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Pre-Assigned No_]), RTRIM(h.[User ID]),
               (SELECT SUM(CAST(l.[Amount] AS decimal(18,2))) FROM {br(sil)} l WHERE l.[Document No_]=h.[No_])
        FROM {br(sih)} h
        JOIN {br(sihx)} e ON e.[No_]=h.[No_]
        WHERE RTRIM(e.{br(cto)})='MPC26-01595'
        ORDER BY h.[No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v)[:22] for v in r))

    ph = f"{IBIZA}$Purchase Header${APP}"
    pl = f"{IBIZA}$Purchase Line${APP}"
    phe = f"{IBIZA}$Purchase Header${APP}$ext"
    print("=== Borradores compra Ibiza IBC26-00454 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date],
               (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2))) FROM {br(pl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
        FROM {br(ph)} h
        JOIN {br(phe)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(e.{br(cto)})='IBC26-00454'
        ORDER BY h.[No_]
        """
    )
    rows = cur.fetchall()
    total = 0
    for r in rows:
        total += float(r[2] or 0)
        print(r[0], str(r[1])[:10], r[2])
    print("borradores compra", len(rows), "suma", total)

    pih = f"{IBIZA}$Purch_ Inv_ Header${APP}"
    pihx = f"{IBIZA}$Purch_ Inv_ Header${APP}$ext"
    pil = f"{IBIZA}$Purch_ Inv_ Line${APP}"
    print("=== Compras registradas Ibiza del contrato ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Vendor Invoice No_]), RTRIM(h.[Pre-Assigned No_]),
               (SELECT SUM(CAST(l.[Amount] AS decimal(18,2))) FROM {br(pil)} l WHERE l.[Document No_]=h.[No_])
        FROM {br(pih)} h
        JOIN {br(pihx)} e ON e.[No_]=h.[No_]
        WHERE RTRIM(e.{br(cto)})='IBC26-00454'
        ORDER BY h.[No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v)[:22] for v in r))

    print("\n=== MHC compra por factura proveedor o nº 05975 ===")
    phm = f"{MALLA}$Purchase Header${APP}"
    plm = f"{MALLA}$Purchase Line${APP}"
    cur.execute(
        f"""
        SELECT h.[Document Type], RTRIM(h.[No_]), h.[Posting Date],
               RTRIM(h.[Vendor Invoice No_]), RTRIM(h.[Buy-from Vendor Name])
        FROM {br(phm)} h
        WHERE h.[No_] LIKE '%05975%' OR h.[Vendor Invoice No_] LIKE '%H1047%'
        """
    )
    open_rows = cur.fetchall()
    print("abiertas", len(open_rows))
    for r in open_rows:
        print("|".join("" if v is None else str(v) for v in r))
        cur.execute(
            f"""
            SELECT [Line No_], RTRIM([No_]), RTRIM([Description]), [Quantity], [Line Amount]
            FROM {br(plm)}
            WHERE [Document Type]=? AND [Document No_]=?
            ORDER BY [Line No_]
            """,
            r[0], r[1],
        )
        for ln in cur.fetchall():
            print("  ", "|".join("" if v is None else str(v) for v in ln))

    pihm = f"{MALLA}$Purch_ Inv_ Header${APP}"
    pilm = f"{MALLA}$Purch_ Inv_ Line${APP}"
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Vendor Invoice No_]), RTRIM(h.[Buy-from Vendor Name]),
               RTRIM(h.[Pre-Assigned No_])
        FROM {br(pihm)} h
        WHERE h.[Vendor Invoice No_] LIKE '%H1047%' OR h.[Pre-Assigned No_] LIKE '%05975%'
        """
    )
    print("registradas")
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v) for v in r))
        cur.execute(
            f"""
            SELECT [Line No_], RTRIM([No_]), RTRIM([Description]), [Quantity], [Amount]
            FROM {br(pilm)} WHERE [Document No_]=? ORDER BY [Line No_]
            """,
            r[0],
        )
        for ln in cur.fetchall():
            print("  ", "|".join("" if v is None else str(v) for v in ln))

    print("\n=== Pedido Menorca fechas de linea ===")
    msl = f"{MENORCA}$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT [Line No_], RTRIM([No_]), RTRIM([Description]), [Quantity], [Unit Price], [Line Amount],
               [$systemCreatedAt]
        FROM {br(msl)}
        WHERE [Document Type]=1 AND [Document No_]='MHC26-00384'
        ORDER BY [Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v) for v in r))

    print("=== Cliente MPC26-01419 ===")
    cur.execute(
        f"""
        SELECT RTRIM([Sell-to Customer No_]), RTRIM([Sell-to Customer Name])
        FROM {br(sh)} WHERE [Document Type]=1 AND [No_]='MPC26-01419'
        """
    )
    row = cur.fetchone()
    print(row)

    cn.close()


if __name__ == "__main__":
    main()
