# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
G = "7a7d3479-e693-4f3d-8336-aac424523182"


def main():
    e = {k.strip(): v.strip() for line in ENV.read_text(encoding="utf-8").splitlines() if "=" in line and not line.strip().startswith("#") for k, v in [line.split("=", 1)]}
    cn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()
    ext = f"{CO}$Purch_ Rcpt_ Line${APP}$ext"
    fields = [
        f"Linea de proyecto${G}",
        f"Empresa Origen${G}",
        f"Proyecto Origen${G}",
        f"Recurso${G}",
        f"Recurso Agrupado${G}",
        f"Fecha inicial recurso${G}",
        f"Fecha final recurso${G}",
    ]
    sel = ", ".join(f"[{f}]" for f in fields)
    cur.execute(
        f"SELECT {sel} FROM [{ext}] WHERE [Document No_]=? AND [Line No_]=?",
        "ALCO26-0769",
        666,
    )
    row = cur.fetchone()
    print("Albarán línea 666 ext:")
    for f, v in zip(fields, row):
        print(f"  {f.split('$')[0]}: {v!r}")

    po_ext = f"{CO}$Purchase Line${APP}$ext"
    fields2 = [
        f"Linea de proyecto${G}",
        f"No linea proyecto${G}",
        f"Empresa Origen${G}",
        f"Proyecto Origen${G}",
        f"Recurso${G}",
    ]
    sel2 = ", ".join(f"[{f}]" for f in fields2)
    cur.execute(
        f"SELECT {sel2} FROM [{po_ext}] WHERE [Document No_]=? AND [Document Type]=1 AND [Line No_]=?",
        "PC26-00279",
        666,
    )
    row2 = cur.fetchone()
    print("\nPedido línea 666 ext:")
    for f, v in zip(fields2, row2):
        print(f"  {f.split('$')[0]}: {v!r}")

    # mirror project M1395
    cur.execute(
        f"SELECT [No_], [Description] FROM [Malla Publicidad$Job${APP}] WHERE [No_] IN ('PR26-M1395','PR26-I0398')"
    )
    print("\nJobs:")
    for r in cur.fetchall():
        print(" ", r)

    cn.close()


if __name__ == "__main__":
    main()