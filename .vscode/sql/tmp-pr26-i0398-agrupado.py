# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
PROY = "PR26-I0398"
PROD = "111080000023"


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
        """
        SELECT t.name, c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id=t.object_id
        WHERE t.name LIKE ? AND c.name LIKE '%Agrupado%'
        """,
        f"{CO}%Resource%",
    )
    for tbl, col in cur.fetchall():
        cur.execute(f"SELECT [{col}] FROM [{tbl}] WHERE [No_]=?", PROD)
        print(f"Prod agrupado en {tbl}: {cur.fetchone()}")

    cur.execute(
        """
        SELECT t.name, c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id=t.object_id
        WHERE t.name LIKE ? AND c.name LIKE '%Recurso Agrupado%'
        """,
        f"{CO}%Reserva%",
    )
    rsv_cols = cur.fetchall()
    if not rsv_cols:
        print("No reserva table")
        cn.close()
        return
    rsv_tbl, agr_f = rsv_cols[0][0], rsv_cols[0][1]
    cur.execute(
        f"SELECT COUNT(*) FROM [{rsv_tbl}] WHERE [{agr_f}]=?",
        PROD,
    )
    print(f"Reservas con Recurso Agrupado={PROD}:", cur.fetchone()[0])
    cur.execute(
        f"SELECT COUNT(*) FROM [{rsv_tbl}] WHERE [{agr_f}]=? AND [Nº Proyecto]=?",
        PROD,
        PROY,
    )
    print(f"  de ellas en {PROY}:", cur.fetchone()[0])
    cur.execute(
        f"""
        SELECT TOP 20 [Nº Proyecto], [Nº Recurso]
        FROM [{rsv_tbl}] WHERE [{agr_f}]=? AND [Nº Proyecto]<>?
        """,
        PROD,
        PROY,
    )
    print("  otras muestras:")
    for r in cur.fetchall():
        print("   ", r)
    cn.close()


if __name__ == "__main__":
    main()