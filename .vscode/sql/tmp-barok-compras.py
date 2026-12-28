# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"


def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name):
    return "[" + name.replace("]", "]]") + "]"


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=60,
    )
    cur = cn.cursor()
    cto = f"Nº Contrato${EXT}"
    proy = f"Nº Proyecto${EXT}"
    ph = f"{MALLA}$Purchase Header${APP}"
    px = f"{MALLA}$Purchase Header${APP}$ext"
    pl = f"{MALLA}$Purchase Line${APP}"
    cur.execute(
        f"""
        SELECT h.[Document Type], RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Buy-from Vendor Name]),
               RTRIM(h.[Posting No_]), RTRIM(ISNULL(e.{br(cto)}, '')), RTRIM(ISNULL(e.{br(proy)}, '')),
               h.[$systemCreatedAt],
               (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2))) FROM {br(pl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
        FROM {br(ph)} h
        JOIN {br(px)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(e.{br(cto)}) IN ('MPC26-01643','MPC26-01780')
        ORDER BY h.[No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))
    print("--- lineas primera y recursos ---")
    cur.execute(
        f"""
        SELECT RTRIM(l.[Document No_]), l.[Line No_], RTRIM(l.[No_]), RTRIM(l.[Description]),
               l.[Quantity], l.[Line Amount], RTRIM(l.[Job No_])
        FROM {br(pl)} l
        WHERE l.[Document Type]=2 AND l.[Document No_] BETWEEN 'FBO26-05588' AND 'FBO26-05600'
        ORDER BY l.[Document No_], l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))
    cn.close()


if __name__ == "__main__":
    main()
