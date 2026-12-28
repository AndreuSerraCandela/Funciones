# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"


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
    rows = cur.fetchall()
    tbl, col = rows[0][0], rows[0][1]
    for no in ["21-00015-01", "21-01371-01", "ALQ.OPI", "111080000023"]:
        cur.execute(f"SELECT [{col}] FROM [{tbl}] WHERE [No_]=?", no)
        print(no, "agrupado=", cur.fetchone())

    cur.execute(
        f"SELECT [Fechas Flexibles$7a7d3479-e693-4f3d-8336-aac424523182] "
        f"FROM [{CO}$Job$7a7d3479-e693-4f3d-8336-aac424523182] WHERE [No_]='PR26-I0398'"
    )
    try:
        print("Job Fechas Flexibles:", cur.fetchone())
    except pyodbc.Error as ex:
        print("job ext err", ex.args[0][:60])
        cur.execute(
            "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
            f"WHERE t.name LIKE '{CO}%Job%' AND c.name LIKE '%Flexible%'"
        )
        print("flex cols:", [r[0] for r in cur.fetchall()])
    cn.close()


if __name__ == "__main__":
    main()