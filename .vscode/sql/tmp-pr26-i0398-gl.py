# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
PROY = "PR26-I0398"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
CO = "Ibiza Publicidad, S_A_"


def env_load():
    d = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def main():
    e = env_load()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()

    rel = f"{CO}$Produccines Relacionadas${EXT}"
    cur.execute(
        "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
        "WHERE t.name=? ORDER BY c.column_id",
        rel,
    )
    cols = [r[0] for r in cur.fetchall()]
    print("REL cols:", cols)
    cur.execute(f"SELECT * FROM [{rel}] WHERE [Job No_] = ? ORDER BY [Line No_]", PROY)
    rows = cur.fetchall()
    print(f"REL rows: {len(rows)}")
    for row in rows:
        d = dict(zip(cols, row))
        print(d)

    gle = f"{CO}$G_L Entry${APP}"
    cur.execute(
        f"""
        SELECT [Entry No_], [G_L Account No_], [Global Dimension 1 Code], [Global Dimension 2 Code],
               [Job No_], [Amount], [Description]
        FROM [{gle}]
        WHERE [Document No_] = 'ALCO26-0769'
        ORDER BY [Entry No_]
        """
    )
    dims = set()
    print("\nGL ALCO26-0769:")
    for r in cur.fetchall():
        dims.add(r[3])
        print(r)

    res = f"{CO}$Resource${APP}"
    rese = f"{CO}$Resource${EXT}"
    cur.execute(
        "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
        "WHERE t.name=? AND c.name LIKE '%Empresa%Origen%'",
        rese,
    )
    emp_col = cur.fetchone()
    emp_col = emp_col[0] if emp_col else None

    print("\nDim2 en asiento -> recurso Ibiza / prefijo:")
    for d in sorted(dims):
        if not d:
            continue
        cur.execute(f"SELECT [No_], [Name] FROM [{res}] WHERE [No_] = ?", d)
        rr = cur.fetchone()
        if rr:
            extra = ""
            if emp_col:
                cur.execute(
                    f"SELECT [{emp_col}] FROM [{rese}] WHERE [No_] = ?", d
                )
                eo = cur.fetchone()
                if eo and eo[0]:
                    extra = f" empresa_origen={eo[0]}"
            print(f"  {d}: {rr[1]}{extra}")
        else:
            print(f"  {d}: (no es nº recurso en Ibiza)")

    # Producción recurso default dim
    cur.execute(f"SELECT [No_], [Name] FROM [{res}] WHERE [No_] = '111080000023'")
    print("\nProd recurso:", cur.fetchone())
    cur.execute(
        """
        SELECT [Dimension Code], [Dimension Value Code]
        FROM [Ibiza Publicidad, S_A_$Default Dimension$437dbf0e-84ff-417a-965d-ed2bb9650972]
        WHERE [Table ID] = 156 AND [No_] = '111080000023'
        """
    )
    print("Default dims prod:", cur.fetchall())

    # Reservas proyecto periodo julio
    rsv = f"{CO}$Reserva${EXT}"
    cur.execute(
        "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id WHERE t.name=?",
        rsv,
    )
    if cur.fetchone():
        pass
    # tabla Reserva en extensión Malla
    rsvt = f"{CO}$Reserva${EXT}"
    try:
        cur.execute(
            f"""
            SELECT TOP 40 [Nº Reserva], [Nº Proyecto], [Nº Recurso], [Fecha inicio], [Fecha Fin]
            FROM [{rsvt}] WHERE [Nº Proyecto] = ?
            ORDER BY [Nº Recurso]
            """,
            PROY,
        )
        print("\nReservas (sample):")
        for r in cur.fetchall():
            print(" ", r)
    except pyodbc.Error:
        print("\n(Reserva: tabla no encontrada con ext)")

    # Líneas archivo post-desglose
    pla = f"{CO}$Purchase Line Archive${APP}"
    cur.execute(
        f"""
        SELECT [Line No_], [No_], [Recurso], [Shortcut Dimension 2 Code], [Job No_],
               [Amount], [Empresa Origen$7a7d3479-e693-4f3d-8336-aac424523182],
               [Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182]
        FROM [{pla}]
        WHERE [Document No_] = 'ALCO26-0769'
        ORDER BY [Line No_]
        """
    )
    print("\nPurchase Line Archive (desglose albarán):")
    arch_dims = set()
    for r in cur.fetchall():
        arch_dims.add(r[3])
        print(r)

    print("\nRecursos dim2 en archivo no 21-*:")
    for d in sorted(arch_dims):
        if not d or str(d).startswith("21-"):
            continue
        cur.execute(f"SELECT [No_], [Name] FROM [{res}] WHERE [No_] = ?", d)
        print(f"  {d}:", cur.fetchone())

    # recurso 15
    for code in ("15", "111080000023"):
        cur.execute(f"SELECT [No_], [Name] FROM [{res}] WHERE [No_] = ?", code)
        print(f"Recurso {code}:", cur.fetchone())

    dv = f"{CO}$Dimension Value${APP}"
    bad = ["01", "18", "44", "45", "46", "47", "48", "49", "50", "51"]
    print("\nDimension Value (dim2 contabilizado):")
    for code in bad:
        cur.execute(
            f"SELECT [Dimension Code], [Code], [Name] FROM [{dv}] WHERE [Code] = ?",
            code,
        )
        print(code, cur.fetchall())

    # ¿existen como recurso Malla?
    mres = f"Malla Publicidad$Resource${APP}"
    print("\nMisma clave en Malla Resource:")
    for code in bad + ["21-00015-01"]:
        cur.execute(f"SELECT [No_], [Name] FROM [{mres}] WHERE [No_] = ?", code)
        r = cur.fetchone()
        if r:
            print(" ", r)

    from collections import Counter

    cur.execute(
        f"""
        SELECT [Global Dimension 2 Code], COUNT(*), SUM([Amount])
        FROM [{gle}]
        WHERE [Document No_] = 'ALCO26-0769' AND [G_L Account No_] = '600000001'
        GROUP BY [Global Dimension 2 Code]
        ORDER BY [Global Dimension 2 Code]
        """
    )
    print("\nReparto contable por dim2:")
    for r in cur.fetchall():
        print(r)

    dd = f"{CO}$Default Dimension${APP}"
    gle_setup = "SELECT TOP 1 [Global Dimension 1 Code], [Global Dimension 2 Code] FROM [Ibiza Publicidad, S_A_$General Ledger Setup$437dbf0e-84ff-417a-965d-ed2bb9650972]"
    cur.execute(gle_setup)
    setup = cur.fetchone()
    print("\nGL Setup dims:", setup)
    dim1, dim2 = setup[0], setup[1]

    sops = [
        "21-00015-01", "21-00017-02", "21-01371-01", "21-01362-01", "21-01206-01",
    ]
    print("\nDefault Dimension soportes Ibiza (dim contable):")
    for sop in sops:
        cur.execute(
            f"""
            SELECT [Dimension Code], [Dimension Value Code]
            FROM [{dd}] WHERE [Table ID] = 156 AND [No_] = ?
            ORDER BY [Dimension Code]
            """,
            sop,
        )
        dims = cur.fetchall()
        emp = ""
        cur.execute(
            f"SELECT [Empresa Origen$7a7d3479-e693-4f3d-8336-aac424523182] "
            f"FROM [{rese}] WHERE [No_] = ?",
            sop,
        )
        eo = cur.fetchone()
        if eo and eo[0]:
            emp = f" empresa_origen={eo[0]}"
        d2 = next((v for c, v in dims if c == dim2), "")
        print(f"  {sop}{emp} -> {dim2}={d2}, all={dims}")

    cn.close()


if __name__ == "__main__":
    main()