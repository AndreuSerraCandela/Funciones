# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
PROY = "PR26-I0398"
MALLA = "PR26-M1395"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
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

    msih = f"Malla Publicidad$Sales Invoice Header${APP}"
    msil = f"Malla Publicidad$Sales Invoice Line${APP}"
    cur.execute(
        f"SELECT [No_],[Posting Date],[Sell-to Customer No_],[Sell-to Customer Name] "
        f"FROM [{msih}] WHERE [No_] = ?",
        MALLA_INV,
    )
    print("Malla hdr:", cur.fetchone())
    cur.execute(
        f"""
        SELECT [Line No_], [No_], [Description], [Job No_], [Shortcut Dimension 2 Code],
               [Amount], [Quantity]
        FROM [{msil}] WHERE [Document No_] = ? ORDER BY [Line No_]
        """,
        MALLA_INV,
    )
    for r in cur.fetchall():
        print(" line:", r)

    gle_m = f"Malla Publicidad$G_L Entry${APP}"
    cur.execute(
        f"""
        SELECT [G_L Account No_], [Global Dimension 1 Code], [Global Dimension 2 Code],
               [Job No_], SUM([Amount])
        FROM [{gle_m}] WHERE [Document No_] = ?
        GROUP BY [G_L Account No_], [Global Dimension 1 Code], [Global Dimension 2 Code], [Job No_]
        ORDER BY [G_L Account No_], [Global Dimension 2 Code]
        """,
        MALLA_INV,
    )
    print("\nMalla GL grouped:")
    for r in cur.fetchall():
        print(" ", r)

    gle_i = f"Ibiza Publicidad, S_A_$G_L Entry${APP}"
    print("\n=== IBIZA EX26-I0792 — detalle dim2 en 700 ===")
    cur.execute(
        f"""
        SELECT [Global Dimension 2 Code], COUNT(*), SUM([Amount])
        FROM [{gle_i}] WHERE [Document No_] = ? AND [G_L Account No_] LIKE '700%'
        GROUP BY [Global Dimension 2 Code]
        """,
        IBIZA_INV,
    )
    for r in cur.fetchall():
        print(" ", r)

    print("\n=== COMPRA ALCO26-0769 coste 600 dim2 ===")
    cur.execute(
        f"""
        SELECT [Global Dimension 2 Code], COUNT(*), SUM([Amount])
        FROM [{gle_i}] WHERE [Document No_] = 'ALCO26-0769' AND [G_L Account No_] = '600000001'
        GROUP BY [Global Dimension 2 Code] ORDER BY [Global Dimension 2 Code]
        """
    )
    compra = cur.fetchall()
    for r in compra:
        print(" ", r)
    not21 = [r[0] for r in compra if r[0] and not str(r[0]).startswith("21-")]
    print(f"  dim2 que NO son 21-*: {len(not21)} -> {not21[:20]}")

    print("\n=== Job en cabecera vs líneas factura Ibiza ===")
    sil = f"Ibiza Publicidad, S_A_$Sales Invoice Line${APP}"
    cur.execute(
        f"SELECT DISTINCT [Job No_] FROM [{sil}] WHERE [Document No_] = ?", IBIZA_INV
    )
    print(" líneas Job:", [r[0] for r in cur.fetchall()])
    cur.execute(
        f"SELECT DISTINCT [Job No_] FROM [{gle_i}] WHERE [Document No_] = ?", IBIZA_INV
    )
    print(" GL Job:", [r[0] for r in cur.fetchall()])

    print("\n=== Cliente 10 SECURITAS? ===")
    cust = f"Ibiza Publicidad, S_A_$Customer${APP}"
    cur.execute(f"SELECT [No_], [Name] FROM [{cust}] WHERE [No_] = '10'")
    print(cur.fetchone())

    print("\n=== Pedido venta Ibiza ligado (Job I0398) ===")
    sh = f"Ibiza Publicidad, S_A_$Sales Header${APP}"
    sl = f"Ibiza Publicidad, S_A_$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT TOP 5 h.[No_], h.[Document Type], SUM(l.[Amount])
        FROM [{sh}] h
        JOIN [{sl}] l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
        WHERE l.[Job No_] = ?
        GROUP BY h.[No_], h.[Document Type]
        """,
        PROY,
    )
    print(cur.fetchall())

    cn.close()


if __name__ == "__main__":
    main()