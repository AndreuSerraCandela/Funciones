# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
PROY = "PR26-I0398"


def main():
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
    rese = f"{CO}$Resource${EXT}"
    cur.execute(
        """
        SELECT t.name, c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id=t.object_id
        WHERE t.name LIKE ? AND c.name = 'Empresa Origen'
        """,
        f"{CO}%Resource%",
    )
    rows = cur.fetchall()
    if not rows:
        print("No Resource table with Empresa Origen")
        cn.close()
        return
    rese, emp = rows[0][0], rows[0][1]
    nemp = "Nº En Empresa origen"
    print("Resource table:", rese)

    jpl = f"{CO}$Job Planning Line${APP}"
    cur.execute(
        f"SELECT [No_] FROM [{jpl}] WHERE [Job No_]=? AND [Line No_]>=60000",
        PROY,
    )
    sops = [r[0] for r in cur.fetchall()]

    print("Soportes con empresa origen / espejo Malla:")
    malla_nos = []
    for no in sops:
        cur.execute(f"SELECT [{emp}], [{nemp}] FROM [{rese}] WHERE [No_]=?", no)
        row = cur.fetchone()
        if row and (row[0] or row[1]):
            print(f"  {no}: empresa={row[0]}, n_en_origen={row[1]}")
            if row[0] and "Malla" in str(row[0]):
                malla_nos.append((no, row[1]))

    dd_ib = f"{CO}$Default Dimension${APP}"
    dd_ma = f"Malla Publicidad$Default Dimension${APP}"
    cur.execute(
        f"SELECT [Global Dimension 2 Code] FROM [{CO}$General Ledger Setup${APP}]"
    )
    dim2 = cur.fetchone()[0]

    print(f"\nPROGRAMA ({dim2}) Ibiza vs Malla espejo (soportes con Malla):")
    for ib_no, ma_no in malla_nos[:15]:
        cur.execute(
            f"SELECT [Dimension Value Code] FROM [{dd_ib}] WHERE [Table ID]=156 AND [No_]=? AND [Dimension Code]=?",
            ib_no,
            dim2,
        )
        ib = cur.fetchone()
        if ma_no:
            cur.execute(
                f"SELECT [Dimension Value Code] FROM [{dd_ma}] WHERE [Table ID]=156 AND [No_]=? AND [Dimension Code]=?",
                ma_no,
                dim2,
            )
            ma = cur.fetchone()
            cur.execute(
                f"SELECT [Name] FROM [Malla Publicidad$Resource${APP}] WHERE [No_]=?",
                ma_no,
            )
            mn = cur.fetchone()
            print(
                f"  Ibiza {ib_no} PROG={ib[0] if ib else '?'} "
                f"-> Malla {ma_no} ({mn[0] if mn else '?'}) PROG={ma[0] if ma else '?'}"
            )

    rel = f"{CO}$Produccines Relacionadas${EXT}"
    cur.execute(f"SELECT [No_2] FROM [{rel}] WHERE [Job No_]=?", PROY)
    linked = {r[0] for r in cur.fetchall()}
    with_malla = [no for no in sops if no in linked]
    print(f"\nEn producciones relacionadas: {len(linked)} soportes")
    for no in sorted(with_malla):
        cur.execute(f"SELECT [{emp}], [{nemp}] FROM [{rese}] WHERE [No_]=?", no)
        row = cur.fetchone()
        tag = "MALLA_ESPEJO" if row and row[0] and "Malla" in str(row[0]) else "solo_ibiza"
        print(f"  {no}: {tag}")

    cn.close()


if __name__ == "__main__":
    main()