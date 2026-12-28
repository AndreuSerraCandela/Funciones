# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
PROY = "PR26-I0398"
MALLA = "PR26-M1395"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA_INV = "EX26-I0792"
MALLA_INV = "EX26-M4664"


def main() -> None:
    e = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            e[k.strip()] = v.strip()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()

    def gle_reparto(co: str, doc: str, account_like: str) -> None:
        gle = f"{co}$G_L Entry${APP}"
        cur.execute(
            f"""
            SELECT [Global Dimension 2 Code], COUNT(*), SUM([Amount])
            FROM [{gle}]
            WHERE [Document No_] = ? AND [G_L Account No_] LIKE ?
            GROUP BY [Global Dimension 2 Code]
            ORDER BY [Global Dimension 2 Code]
            """,
            doc,
            account_like,
        )
        rows = cur.fetchall()
        dims = [r[0] for r in rows if r[0]]
        not21 = [d for d in dims if not str(d).startswith("21-")]
        print(f"  {co} {doc} account {account_like}: dims={len(dims)} sin21={len(not21)}")
        for r in rows:
            print(f"    {r}")

    print("=== IBIZA factura", IBIZA_INV, "===")
    sih = f"Ibiza Publicidad, S_A_$Sales Invoice Header${APP}"
    sil = f"Ibiza Publicidad, S_A_$Sales Invoice Line${APP}"
    cur.execute(f"SELECT * FROM [{sih}] WHERE [No_] = ?", IBIZA_INV)
    cols = [d[0] for d in cur.description]
    row = cur.fetchone()
    if row:
        d = dict(zip(cols, row))
        for k in (
            "No_",
            "Posting Date",
            "Sell-to Customer No_",
            "Bill-to Customer No_",
            "External Document No_",
            "Order No_",
            "Amount",
            "Amount Including VAT",
        ):
            print(f"  {k}: {d.get(k)}")

    cur.execute(
        f"""
        SELECT [Line No_], [Type], [No_], [Description], [Job No_], [Job Task No_],
               [Shortcut Dimension 2 Code], [Amount], [Quantity]
        FROM [{sil}]
        WHERE [Document No_] = ?
        ORDER BY [Line No_]
        """,
        IBIZA_INV,
    )
    lines = cur.fetchall()
    print(f"  líneas factura: {len(lines)}")
    dim2s = set()
    jobs = set()
    for ln in lines:
        dim2s.add(ln[6])
        jobs.add(ln[4])
        print("   ", ln)
    print("  Job No_ en líneas:", jobs)
    print("  dim2 distintos:", len(dim2s), "muestra:", sorted(d for d in dim2s if d)[:15])

    gle = f"Ibiza Publicidad, S_A_$G_L Entry${APP}"
    cur.execute(
        f"""
        SELECT [Entry No_], [G_L Account No_], [Global Dimension 1 Code], [Global Dimension 2 Code],
               [Job No_], [Amount], [Description]
        FROM [{gle}] WHERE [Document No_] = ? ORDER BY [Entry No_]
        """,
        IBIZA_INV,
    )
    print("  GL entries:", cur.rowcount if hasattr(cur, "rowcount") else "")
    for r in cur.fetchall()[:15]:
        print("   ", r)
    print("  Reparto ingresos:")
    gle_reparto("Ibiza Publicidad, S_A_", IBIZA_INV, "7%")

    print("\n=== MALLA factura", MALLA_INV, "===")
    msih = f"Malla Publicidad$Sales Invoice Header${APP}"
    msil = f"Malla Publicidad$Sales Invoice Line${APP}"
    cur.execute(f"SELECT [No_],[Posting Date],[Sell-to Customer No_],[Amount] FROM [{msih}] WHERE [No_] = ?", MALLA_INV)
    print(" hdr:", cur.fetchone())
    cur.execute(
        f"""
        SELECT [Line No_], [No_], [Description], [Job No_], [Shortcut Dimension 2 Code], [Amount]
        FROM [{msil}] WHERE [Document No_] = ? ORDER BY [Line No_]
        """,
        MALLA_INV,
    )
    mlines = cur.fetchall()
    print(f"  líneas: {len(mlines)}")
    for ln in mlines:
        print("   ", ln)
    gle_reparto("Malla Publicidad", MALLA_INV, "7%")

    print("\n=== Enlaces Ibiza pedido/envío ===")
    sh = f"Ibiza Publicidad, S_A_$Sales Header${APP}"
    sl = f"Ibiza Publicidad, S_A_$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT h.[No_], h.[Document Type], COUNT(l.[Line No_])
        FROM [{sh}] h
        JOIN [{sl}] l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
        WHERE l.[Job No_] = ?
        GROUP BY h.[No_], h.[Document Type]
        """,
        PROY,
    )
    print(" Sales headers:", cur.fetchall())

    ssh = f"Ibiza Publicidad, S_A_$Sales Shipment Header${APP}"
    sshe = f"Ibiza Publicidad, S_A_$Sales Shipment Header${EXT}$ext"
    PROY_COL = "Nº Proyecto$7a7d3479-e693-4f3d-8336-aac424523182"
    cur.execute(
        f"""
        SELECT h.[No_], h.[Posting Date], h.[Order No_], he.[{PROY_COL}]
        FROM [{ssh}] h
        LEFT JOIN [{sshe}] he ON he.[No_] = h.[No_]
        WHERE he.[{PROY_COL}] = ?
        ORDER BY h.[No_]
        """,
        PROY,
    )
    ships = cur.fetchall()
    print(" Shipments por Nº Proyecto ext:", ships)

    ssl = f"Ibiza Publicidad, S_A_$Sales Shipment Line${APP}"
    for ship in ships:
        cur.execute(
            f"""
            SELECT [Line No_], [No_], [Description], [Job No_], [Shortcut Dimension 2 Code], [Quantity]
            FROM [{ssl}] WHERE [Document No_] = ? ORDER BY [Line No_]
            """,
            ship[0],
        )
        slines = cur.fetchall()
        d2 = {r[4] for r in slines}
        print(f"  {ship[0]} lines={len(slines)} dim2={len(d2)} sin21={[d for d in d2 if d and not str(d).startswith('21-')]}")

    print("\n=== Comparación coste albarán vs ingreso factura (dim2) ===")
    cur.execute(
        f"""
        SELECT [Global Dimension 2 Code], SUM([Amount])
        FROM [{gle}]
        WHERE [Document No_] = 'ALCO26-0769' AND [G_L Account No_] = '600000001'
        GROUP BY [Global Dimension 2 Code]
        """
    )
    cost = {r[0]: float(r[1]) for r in cur.fetchall()}
    cur.execute(
        f"""
        SELECT [Global Dimension 2 Code], SUM([Amount])
        FROM [{gle}]
        WHERE [Document No_] = ? AND [G_L Account No_] LIKE '7%'
        GROUP BY [Global Dimension 2 Code]
        """,
        IBIZA_INV,
    )
    income = {r[0]: float(r[1]) for r in cur.fetchall()}
    cost_dims = set(cost)
    inc_dims = set(income)
    print("  coste dims:", len(cost_dims), "ingreso dims:", len(inc_dims))
    print("  solo coste:", sorted(d for d in cost_dims - inc_dims if d)[:20])
    print("  solo ingreso:", sorted(d for d in inc_dims - cost_dims if d)[:20])
    print("  intersección 21-*:", [d for d in cost_dims & inc_dims if d and str(d).startswith("21-")][:10])

    print("\n=== JPL tipos y facturación Ibiza ===")
    jpl = f"Ibiza Publicidad, S_A_$Job Planning Line${APP}"
    cur.execute(
        f"""
        SELECT [Line No_], [Type], [No_], [Description], [Qty_ to Invoice], [Qty_ Invoiced],
               [Line Amount], [Total Price (LCY)]
        FROM [{jpl}] WHERE [Job No_] = ? ORDER BY [Line No_]
        """,
        PROY,
    )
    for r in cur.fetchall():
        if r[1] in (0, 1, 2, 3, 4):
            print(" ", r)

    cn.close()


if __name__ == "__main__":
    main()