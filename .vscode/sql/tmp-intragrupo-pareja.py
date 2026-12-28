# -*- coding: utf-8 -*-
"""Empareja borradores de compra Ibiza con las ventas duplicadas. Solo lectura."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA = "Ibiza Publicidad, S_A_"
MALLA = "Malla Publicidad"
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
        timeout=120,
    )
    cur = cn.cursor()
    ph = f"{IBIZA}$Purchase Header${APP}"
    px = f"{IBIZA}$Purchase Header${APP}$ext"
    pl = f"{IBIZA}$Purchase Line${APP}"
    plx = f"{IBIZA}$Purchase Line${APP}$ext"
    hc = colset(cur, ph)
    pec = colset(cur, px)
    plc = colset(cur, pl)
    plxc = colset(cur, plx)
    print("PH link cols:", [c for c in hc + pec if any(k in c for k in ("Invoice", "Reference", "Contrato", "Proyecto", "Vendor", "Posting No_", "Status", "Your"))])
    print("PL ext:", [c.split("$")[0] for c in plxc if any(k in c for k in ("Inter", "Venta", "Origen", "Contrato", "Empresa", "Doc"))])

    price = "Direct Unit Cost" if "Direct Unit Cost" in plc else "Unit Cost"
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], h.[Document Date], RTRIM(h.[Posting No_]),
               RTRIM(h.[Vendor Invoice No_]), RTRIM(h.[Your Reference]), h.[Status],
               h.[$systemCreatedAt],
               RTRIM(l.[No_]), RTRIM(l.[Description]), l.[Quantity], l.[{price}], l.[Line Amount]
        FROM {br(ph)} h
        JOIN {br(pl)} l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'FBO26-01669' AND 'FBO26-01692'
        ORDER BY h.[No_]
        """
    )
    print("\n=== COMPRAS IBIZA ===")
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # ext cabecera contrato / proyecto de esas compras
    cto = next((c for c in pec if c.startswith("Nº Contrato$")), None)
    proy = next((c for c in pec if c.startswith("Nº Proyecto$")), None)
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), RTRIM(ISNULL(e.{br(cto)}, '')), RTRIM(ISNULL(e.{br(proy)}, '')),
               h.[$systemCreatedAt]
        FROM {br(ph)} h
        LEFT JOIN {br(px)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'FBO26-01669' AND 'FBO26-01692'
        ORDER BY h.[$systemCreatedAt], h.[No_]
        """
    )
    print("\n=== EXT COMPRAS ===")
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # diff primera vs segunda tanda si hay 24
    print("\n=== usuario creador ===")
    cur.execute(
        f"""
        SELECT DISTINCT CONVERT(nvarchar(40), h.[$systemCreatedBy])
        FROM {br(ph)} h
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'FBO26-01669' AND 'FBO26-01692'
        """
    )
    print("purchase created by", [r[0] for r in cur.fetchall()])

    # User table
    cur.execute(
        """
        SELECT t.name FROM sys.tables t WHERE t.name LIKE '%$User$' OR t.name = 'User'
        """
    )
    print("user tables", [r[0] for r in cur.fetchall()][:15])

    print("\n=== FBO26-05975 lineas (columnas) ===")
    plm = f"{MALLA}$Purchase Line${APP}"
    plc_m = colset(cur, plm)
    price_m = "Direct Unit Cost" if "Direct Unit Cost" in plc_m else None
    desc = "Description" if "Description" in plc_m else None
    cols = ["Line No_", "Type", "No_", desc, "Quantity", price_m, "Line Amount", "Amount"]
    cols = [c for c in cols if c and c in plc_m]
    cur.execute(
        f"""
        SELECT {", ".join(br(c) for c in cols)}
        FROM {br(plm)}
        WHERE [Document Type]=2 AND RTRIM([Document No_])='FBO26-05975'
        ORDER BY [Line No_]
        """
    )
    print("|".join(cols))
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    phm = f"{MALLA}$Purchase Header${APP}"
    pxm = f"{MALLA}$Purchase Header${APP}$ext"
    print("FBO header created / vendor invoice / status")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Vendor Invoice No_]), h.[Status],
               RTRIM(h.[Posting No_]), h.[$systemCreatedAt], RTRIM(h.[Buy-from Vendor No_])
        FROM {br(phm)} h WHERE h.[Document Type]=2 AND RTRIM(h.[No_])='FBO26-05975'
        """
    )
    print("|".join("" if v is None else str(v).strip() for v in cur.fetchone()))

    print("\n=== Menorca pedido: created de cada linea ===")
    msl = f"{MENORCA}$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT [Line No_], RTRIM([No_]), RTRIM([Description]), [Line Amount], [$systemCreatedAt], [$systemModifiedAt]
        FROM {br(msl)}
        WHERE [Document Type]=1 AND RTRIM([Document No_])='MHC26-00384'
        ORDER BY [Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    sih = f"{MENORCA}$Sales Invoice Header${APP}"
    cur.execute(
        f"""
        SELECT RTRIM([No_]), [$systemCreatedAt], RTRIM([Pre-Assigned No_]), RTRIM([Order No_]),
               RTRIM([User ID])
        FROM {br(sih)} WHERE RTRIM([No_])='EX26-H1047'
        """
    )
    print("FRA", "|".join("" if v is None else str(v).strip() for v in cur.fetchone()))

    # ¿existe el borrador ME261114 aún?
    msh = f"{MENORCA}$Sales Header${APP}"
    cur.execute(
        f"SELECT COUNT(*) FROM {br(msh)} WHERE RTRIM([No_])='ME261114'"
    )
    print("borrador ME261114 aún existe:", cur.fetchone()[0])

    # cliente del contrato Malla MPC26-01419
    sh = f"{MALLA}$Sales Header${APP}"
    cur.execute(
        f"""
        SELECT RTRIM([No_]), RTRIM([Sell-to Customer No_]), RTRIM([Sell-to Customer Name]),
               [Posting Date], [$systemCreatedAt]
        FROM {br(sh)} WHERE [Document Type]=1 AND RTRIM([No_])='MPC26-01419'
        """
    )
    row = cur.fetchone()
    print("MPC26-01419", "|".join("" if v is None else str(v).strip() for v in row) if row else "NO")

    # soportes 21-01009 en el proyecto Malla PR26-M2019 (líneas venta o compra)
    print("\n=== apariciones 21-01009-01 y MAO-Explanada ===")
    for co, tbl in (
        (MALLA, "Sales Line"),
        (MALLA, "Purchase Line"),
        (MENORCA, "Sales Line"),
        (MENORCA, "Sales Invoice Line"),
    ):
        t = f"{co}${tbl}${APP}"
        cs = colset(cur, t)
        if "No_" not in cs:
            continue
        doc = "Document No_" if "Document No_" in cs else None
        if not doc:
            continue
        dtype = ", [Document Type]" if "Document Type" in cs else ""
        cur.execute(
            f"""
            SELECT '{co}', '{tbl}'{dtype}, RTRIM([{doc}]), [Line No_], RTRIM([No_]),
                   RTRIM([Description]), [Line Amount]
            FROM {br(t)}
            WHERE RTRIM([No_])='21-01009-01' OR [Description] LIKE '%Explanada%Vassallo%'
            """
        )
        rows = cur.fetchall()
        print(f"  {co} {tbl}: {len(rows)}")
        for r in rows[:30]:
            print("   ", "|".join("" if v is None else str(v).strip() for v in r))

    cn.close()


if __name__ == "__main__":
    main()
