# -*- coding: utf-8 -*-
"""Fechas de las compras Ibiza que se conservan, para ver si están mensualizadas."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
IBIZA = "Ibiza Publicidad, S_A_"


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


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=60,
    )
    cur = cn.cursor()
    ph = f"{IBIZA}$Purchase Header${APP}"
    pl = f"{IBIZA}$Purchase Line${APP}"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND (c.name LIKE '%Date%' OR c.name LIKE '%Fecha%')
        ORDER BY c.column_id
        """,
        ph,
    )
    date_cols = [r[0] for r in cur.fetchall()]
    print("fechas cabecera:", date_cols)
    sel = ", ".join(f"h.{br(c)}" for c in ("No_", "Posting Date", "Document Date", "Due Date", "Expected Receipt Date", "Order Date") if c in date_cols or c == "No_")
    # No_ siempre
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], h.[Document Date], h.[Due Date], h.[Expected Receipt Date]
        FROM {br(ph)} h
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'FBO26-01669' AND 'FBO26-01680'
        ORDER BY h.[No_]
        """
    )
    print("No|Posting|Document|Due|ExpectedReceipt")
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v)[:19] for v in r))

    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND (c.name LIKE '%Date%' OR c.name LIKE '%Fecha%')
        """,
        pl,
    )
    print("fechas linea:", [r[0] for r in cur.fetchall()])
    cur.execute(
        f"""
        SELECT RTRIM(l.[Document No_]), l.[Expected Receipt Date], l.[Planned Receipt Date], l.[Order Date]
        FROM {br(pl)} l
        WHERE l.[Document Type]=2 AND l.[Document No_] BETWEEN 'FBO26-01669' AND 'FBO26-01680'
        ORDER BY l.[Document No_]
        """
    )
    print("linea Doc|Expected|Planned|OrderDate")
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v)[:19] for v in r))
    cn.close()


if __name__ == "__main__":
    main()
