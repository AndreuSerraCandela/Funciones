# -*- coding: utf-8 -*-
"""Comprobaciones antes de borrar duplicados MPC26-01595 y detalle MHC."""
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


def colset(cur, table: str) -> list[str]:
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? ORDER BY c.column_id
        """,
        table,
    )
    return [r[0] for r in cur.fetchall()]


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=180,
    )
    cur = cn.cursor()

    hdr = f"{MALLA}$Sales Header${APP}"
    hdre = f"{MALLA}$Sales Header${APP}$ext"
    line = f"{MALLA}$Sales Line${APP}"
    linex = f"{MALLA}$Sales Line${APP}$ext"

    print("=== DIFF cabecera par 850 vs 862 (ignora No_, system, timestamp) ===")
    hc = colset(cur, hdr)
    skip = {"No_", "timestamp", "$systemCreatedAt", "$systemModifiedAt", "$systemId", "$systemCreatedBy", "$systemModifiedBy"}
    cols = [c for c in hc if c not in skip]
    sel = ", ".join(f"h.{br(c)}" for c in cols)
    cur.execute(
        f"""
        SELECT {sel} FROM {br(hdr)} h
        WHERE h.[Document Type]=2 AND h.[No_] IN ('ML269850','ML269862')
        ORDER BY h.[No_]
        """
    )
    a, b = cur.fetchall()
    diffs = []
    for c, va, vb in zip(cols, a, b):
        if (va or "") != (vb or "") and str(va).strip() != str(vb).strip():
            diffs.append((c, va, vb))
    print(f"diffs cabecera: {len(diffs)}")
    for d in diffs:
        print(" ", d[0], "|", d[1], "|", d[2])

    print("=== DIFF linea 850 vs 862 ===")
    lc = colset(cur, line)
    lskip = {"Document No_", "timestamp", "$systemCreatedAt", "$systemModifiedAt", "$systemId", "$systemCreatedBy", "$systemModifiedBy"}
    lcols = [c for c in lc if c not in lskip]
    sel = ", ".join(f"l.{br(c)}" for c in lcols)
    cur.execute(
        f"""
        SELECT {sel} FROM {br(line)} l
        WHERE l.[Document Type]=2 AND l.[Document No_] IN ('ML269850','ML269862')
        ORDER BY l.[Document No_]
        """
    )
    rows = cur.fetchall()
    print("lineas", len(rows))
    if len(rows) == 2:
        diffs = [(c, va, vb) for c, va, vb in zip(lcols, rows[0], rows[1]) if str(va).strip() != str(vb).strip()]
        print(f"diffs linea: {len(diffs)}")
        for d in diffs[:40]:
            print(" ", d[0], "|", d[1], "|", d[2])

    print("\n=== Posting No_ / Last Posting de las 24 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), RTRIM(h.[Posting No_]), RTRIM(h.[Last Posting No_]), h.[Status]
        FROM {br(hdr)} h
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'ML269850' AND 'ML269873'
        ORDER BY h.[No_]
        """
    )
    for r in cur.fetchall():
        if (r[1] or "").strip() or (r[2] or "").strip() or r[3] not in (0, None):
            print("REVISAR", r)

    print("\n=== Tablas Malla con esos nº (muestra) ===")
    cur.execute(
        """
        SELECT t.name FROM sys.tables t
        WHERE t.name LIKE 'Malla Publicidad$%'
          AND (
            t.name LIKE '%Sales Comment Line%'
            OR t.name LIKE '%Approval Entry%'
            OR t.name LIKE '%Document Attachment%'
            OR t.name LIKE '%Reservation Entry%'
            OR t.name LIKE '%Cartera%'
            OR t.name LIKE '%Cust_ Ledger%'
            OR t.name LIKE '%G_L Entry%'
            OR t.name LIKE '%VAT Entry%'
            OR t.name LIKE '%Incoming Document%'
            OR t.name LIKE '%Sales Shipment%'
            OR t.name LIKE '%Deferral%'
            OR t.name LIKE '%Facturas a enviar%'
            OR t.name LIKE '%Posted Approval%'
          )
        """
    )
    tables = [r[0] for r in cur.fetchall()]
    for t in tables:
        cs = colset(cur, t)
        doccol = None
        for cand in ("Document No_", "No_", "No_ Borrador factura", "No. Borrador factura"):
            if cand in cs:
                doccol = cand
                break
        if not doccol:
            # buscar columna que contenga Borrador
            for c in cs:
                if "Borrador" in c or c in ("Document No_", "No_"):
                    doccol = c
                    break
        if not doccol:
            continue
        dtype = ""
        if "Document Type" in cs and "Sales" in t:
            dtype = " AND [Document Type] IN (2,0)"
        try:
            cur.execute(
                f"""
                SELECT COUNT(*) FROM {br(t)}
                WHERE RTRIM(CAST({br(doccol)} AS nvarchar(40))) BETWEEN 'ML269850' AND 'ML269873'
                {dtype}
                """
            )
            n = cur.fetchone()[0]
        except pyodbc.Error as ex:
            print("  ERR", t, doccol, ex)
            cn.rollback()
            continue
        if n:
            print(f"  {n:4}  {t}  col={doccol}")

    print("\n=== Pedido MPC26-01595 linea ===")
    cur.execute(
        f"""
        SELECT l.[Line No_], l.[Type], RTRIM(l.[No_]), RTRIM(l.[Description]),
               l.[Quantity], l.[Unit Price], l.[Line Amount]
        FROM {br(line)} l
        WHERE l.[Document Type]=1 AND RTRIM(l.[Document No_])='MPC26-01595'
        """
    )
    for r in cur.fetchall():
        print("|".join(str(v).strip() if v is not None else "" for v in r))

    print("\n=== Compras Ibiza proyecto PR26-I0556 o contrato origen MPC26-01595 ===")
    ph = f"{IBIZA}$Purchase Header${APP}"
    px = f"{IBIZA}$Purchase Header${APP}$ext"
    pl = f"{IBIZA}$Purchase Line${APP}"
    plx = f"{IBIZA}$Purchase Line${APP}$ext"
    pec = colset(cur, px)
    plc = colset(cur, plx)
    proy = next(c for c in pec if c.startswith("Nº Proyecto$"))
    cur.execute(
        f"""
        SELECT h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Buy-from Vendor Name]),
               h.[Posting Date], RTRIM(ISNULL(h.[Vendor Invoice No_], '')),
               RTRIM(ISNULL(e.{br(proy)}, '')),
               (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2))) FROM {br(pl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
        FROM {br(ph)} h
        LEFT JOIN {br(px)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(ISNULL(e.{br(proy)}, '')) = 'PR26-I0556'
        """
    )
    rows = cur.fetchall()
    print(f"cabeceras proyecto I0556: {len(rows)}")
    for r in rows:
        print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    corigen = next((c for c in plc if c.startswith("Contrato Origen")), None)
    if corigen:
        cur.execute(
            f"""
            SELECT l.[Document Type], RTRIM(l.[Document No_]), l.[Line No_],
                   RTRIM(l.[Description]), l.[Line Amount], RTRIM(ISNULL(x.{br(corigen)}, ''))
            FROM {br(pl)} l
            JOIN {br(plx)} x ON x.[Document Type]=l.[Document Type]
              AND x.[Document No_]=l.[Document No_] AND x.[Line No_]=l.[Line No_]
            WHERE RTRIM(ISNULL(x.{br(corigen)}, '')) = 'MPC26-01595'
            """
        )
        rows = cur.fetchall()
        print(f"lineas compra Contrato Origen MPC26-01595: {len(rows)}")
        for r in rows:
            print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== MHC espejo Malla: pedido MPC26-01419 y FBO26-05975 ===")
    sl = f"{MALLA}$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT 'PED '+RTRIM(l.[Document No_]), l.[Line No_], l.[Type], RTRIM(l.[No_]),
               RTRIM(l.[Description]), l.[Quantity], l.[Unit Price], l.[Line Amount]
        FROM {br(sl)} l
        WHERE l.[Document Type]=1 AND RTRIM(l.[Document No_])='MPC26-01419'
        ORDER BY l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    plm = f"{MALLA}$Purchase Line${APP}"
    cur.execute(
        f"""
        SELECT 'FBO', l.[Line No_], l.[Type], RTRIM(l.[No_]), RTRIM(l.[Description]),
               l.[Quantity], l.[Unit Price], l.[Line Amount], l.[Amount]
        FROM {br(plm)} l
        WHERE l.[Document Type]=2 AND RTRIM(l.[Document No_])='FBO26-05975'
        ORDER BY l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # cabecera contrato malla
    he = f"{MALLA}$Sales Header${APP}$ext"
    cto = f"Nº Contrato${EXT}"
    proy_m = f"Nº Proyecto${EXT}"
    cur.execute(
        f"""
        SELECT h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Sell-to Customer Name]),
               h.[Posting Date], RTRIM(ISNULL(e.{br(cto)}, '')), RTRIM(ISNULL(e.{br(proy_m)}, '')),
               (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2))) FROM {br(sl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
        FROM {br(hdr)} h
        LEFT JOIN {br(he)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='MPC26-01419' OR RTRIM(ISNULL(e.{br(cto)}, ''))='MPC26-01419'
        ORDER BY h.[Document Type], h.[No_]
        """
    )
    print("-- docs Malla contrato MPC26-01419 --")
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # factura menorca: dims / job de la linea 425 vs linea facturada
    print("\n=== Menorca linea pedido campos soporte ===")
    msl = f"{MENORCA}$Sales Line${APP}"
    msc = colset(cur, msl)
    interesting = [c for c in msc if any(k in c for k in (
        "Job No_", "Shortcut Dimension", "Description", "No_", "Line Amount",
        "Quantity", "Unit Price", "Gen_ Prod", "VAT Prod",
    ))]
    # limit
    show = [c for c in ("Line No_", "Type", "No_", "Description", "Description 2", "Quantity",
                        "Unit Price", "Line Amount", "Job No_", "Shortcut Dimension 1 Code",
                        "Shortcut Dimension 2 Code") if c in msc]
    sel = ", ".join(br(c) for c in show)
    cur.execute(
        f"SELECT {sel} FROM {br(msl)} WHERE [Document Type]=1 AND RTRIM([Document No_])='MHC26-00384' ORDER BY [Line No_]"
    )
    print("|".join(show))
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    sil = f"{MENORCA}$Sales Invoice Line${APP}"
    sic = colset(cur, sil)
    show2 = [c for c in show if c in sic]
    sel = ", ".join(br(c) for c in show2)
    cur.execute(f"SELECT {sel} FROM {br(sil)} WHERE RTRIM([Document No_])='EX26-H1047' ORDER BY [Line No_]")
    print("FRA", "|".join(show2))
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    cn.close()


if __name__ == "__main__":
    main()
