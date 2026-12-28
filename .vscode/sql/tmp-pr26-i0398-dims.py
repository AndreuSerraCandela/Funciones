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
    cur.execute(
        "SELECT [Global Dimension 1 Code], [Global Dimension 2 Code], "
        "[Shortcut Dimension 3 Code], [Shortcut Dimension 4 Code], [Shortcut Dimension 5 Code] "
        f"FROM [{CO}$General Ledger Setup${APP}]"
    )
    setup = cur.fetchone()
    print("GL Setup shortcut dims:", setup)

    dd = f"{CO}$Default Dimension${APP}"
    dv = f"{CO}$Dimension Value${APP}"
    dim_gl2 = setup[1]

    codes_gl = ["01", "15", "18", "44", "45", "46", "47", "48", "49", "50", "51"]
    print(f"\nValores dim contable 2 ({dim_gl2}) usados en asiento:")
    for c in codes_gl:
        cur.execute(
            f"SELECT [Name] FROM [{dv}] WHERE [Dimension Code]=? AND [Code]=?",
            dim_gl2,
            c,
        )
        name = cur.fetchone()
        print(f"  {c}: {name[0] if name else '?'}")

    jpl = f"{CO}$Job Planning Line${APP}"
    cur.execute(
        f"SELECT [Line No_], [No_] FROM [{jpl}] WHERE [Job No_]=? AND [Line No_]>=60000 ORDER BY [Line No_]",
        PROY,
    )
    supports = cur.fetchall()
    rel = f"{CO}$Produccines Relacionadas${EXT}"
    cur.execute(f"SELECT [Line No_2], [No_2] FROM [{rel}] WHERE [Job No_]=?", PROY)
    linked = {r[0]: r[1] for r in cur.fetchall()}

    print(f"\nSoportes ({len(supports)}), relación producción, {dim_gl2} en Default Dimension:")
    for ln, no in supports:
        cur.execute(
            f"SELECT [Dimension Value Code] FROM [{dd}] WHERE [Table ID]=156 AND [No_]=? AND [Dimension Code]=?",
            no,
            dim_gl2,
        )
        d2 = cur.fetchone()
        d2v = d2[0] if d2 else ""
        flag = "OK" if ln in linked else "SIN_REL"
        print(f"  {flag} L{ln} {no} {dim_gl2}={d2v}")

    # ¿PROGRAMA 44 existe en Malla como recurso?
    mres = f"Malla Publicidad$Resource${APP}"
    for c in ["44", "45", "46"]:
        cur.execute(f"SELECT [No_], [Name] FROM [{mres}] WHERE [No_]=?", c)
        r = cur.fetchone()
        if r:
            print("Malla resource", r)

    cn.close()


if __name__ == "__main__":
    main()