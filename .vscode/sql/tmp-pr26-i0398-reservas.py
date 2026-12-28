# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc
from collections import Counter

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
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
    prod = "111080000023"
    for tbl_suffix in [EXT, APP]:
        try:
            cur.execute(
                "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
                "WHERE t.name=? AND c.name LIKE '%Agrupado%'",
                f"{CO}$Resource${tbl_suffix}",
            )
            agr_col = cur.fetchone()
            if agr_col:
                cur.execute(
                    f"SELECT [{agr_col[0]}] FROM [{CO}$Resource${tbl_suffix}] WHERE [No_]=?",
                    prod,
                )
                print(f"Prod {prod} agrupado ({tbl_suffix}):", cur.fetchone())
        except pyodbc.Error:
            pass

    rsv = f"{CO}$Reserva${EXT}"
    cur.execute(f"SELECT [Nº Recurso] FROM [{rsv}] WHERE [Nº Proyecto]=?", PROY)
    prefs = Counter()
    for (no,) in cur.fetchall():
        prefs[no.split("-")[0] if "-" in no else no[:2]] += 1
    print(f"\nReservas proyecto {PROY} por prefijo recurso:", dict(prefs))
    print(f"Total reservas:", sum(prefs.values()))

    cur.execute(f"SELECT COUNT(*) FROM [{rsv}] WHERE [Nº Proyecto]=? AND [Nº Recurso] LIKE '21-%'", PROY)
    print("Reservas 21-*:", cur.fetchone()[0])
    cur.execute(f"SELECT COUNT(*) FROM [{rsv}] WHERE [Nº Proyecto]=? AND [Nº Recurso] NOT LIKE '21-%'", PROY)
    n_non = cur.fetchone()[0]
    print("Reservas NO 21-*:", n_non)
    cur.execute(
        f"SELECT TOP 15 [Nº Reserva], [Nº Recurso] FROM [{rsv}] WHERE [Nº Proyecto]=? AND [Nº Recurso] NOT LIKE '21-%'",
        PROY,
    )
    print("Sample reservas no Ibiza:")
    for r in cur.fetchall():
        print(" ", r)

    cn.close()


if __name__ == "__main__":
    main()