# -*- coding: utf-8 -*-
"""Qué pasó con ML269850 y ML269862, y con las compras de diciembre."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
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
        timeout=90,
    )
    cur = cn.cursor()
    cto = f"Nº Contrato${EXT}"
    sih = f"{MALLA}$Sales Invoice Header${APP}"
    sihx = f"{MALLA}$Sales Invoice Header${APP}$ext"
    sil = f"{MALLA}$Sales Invoice Line${APP}"
    print("=== Facturas venta registradas del contrato o con preasignado ML269850/862 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Pre-Assigned No_]),
               RTRIM(h.[User ID]), h.[$systemCreatedAt],
               RTRIM(ISNULL(e.{br(cto)}, '')),
               (SELECT SUM(CAST(l.[Amount] AS decimal(18,2))) FROM {br(sil)} l WHERE l.[Document No_]=h.[No_])
        FROM {br(sih)} h
        LEFT JOIN {br(sihx)} e ON e.[No_]=h.[No_]
        WHERE RTRIM(ISNULL(e.{br(cto)}, '')) = 'MPC26-01595'
           OR RTRIM(h.[Pre-Assigned No_]) IN ('ML269850','ML269862')
           OR RTRIM(h.[No_]) IN ('EX26-M8409','EX26-M8410')
        ORDER BY h.[No_]
        """
    )
    rows = cur.fetchall()
    print("n", len(rows))
    for r in rows:
        print("|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== Compras Ibiza que siguen FBO26-01669..01692 ===")
    ph = f"{IBIZA}$Purchase Header${APP}"
    cur.execute(
        f"""
        SELECT RTRIM([No_]), [Posting Date], RTRIM([Vendor Invoice No_]), RTRIM([Posting No_]),
               [$systemCreatedAt]
        FROM {br(ph)}
        WHERE [Document Type]=2 AND [No_] BETWEEN 'FBO26-01669' AND 'FBO26-01692'
        ORDER BY [No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    pih = f"{IBIZA}$Purch_ Inv_ Header${APP}"
    pihx = f"{IBIZA}$Purch_ Inv_ Header${APP}$ext"
    pil = f"{IBIZA}$Purch_ Inv_ Line${APP}"
    proy = f"Nº Proyecto${EXT}"
    print("\n=== Facturas compra registradas Ibiza proyecto PR26-I0556 o vendor inv EX26-M84 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Vendor Invoice No_]),
               RTRIM(h.[Pre-Assigned No_]), RTRIM(h.[User ID]),
               RTRIM(ISNULL(e.{br(proy)}, '')), RTRIM(ISNULL(e.{br(cto)}, '')),
               (SELECT SUM(CAST(l.[Amount] AS decimal(18,2))) FROM {br(pil)} l WHERE l.[Document No_]=h.[No_])
        FROM {br(pih)} h
        LEFT JOIN {br(pihx)} e ON e.[No_]=h.[No_]
        WHERE RTRIM(ISNULL(e.{br(proy)}, '')) = 'PR26-I0556'
           OR RTRIM(h.[Vendor Invoice No_]) IN ('EX26-M8409','EX26-M8410')
           OR RTRIM(h.[Pre-Assigned No_]) BETWEEN 'FBO26-01669' AND 'FBO26-01692'
        ORDER BY h.[No_]
        """
    )
    rows = cur.fetchall()
    print("n", len(rows))
    for r in rows:
        print("|".join("" if v is None else str(v).strip() for v in r))

    cn.close()


if __name__ == "__main__":
    main()
