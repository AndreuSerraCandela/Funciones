# -*- coding: utf-8 -*-
"""Serie V-FAC de Menorca y Grepsa frente a los borradores existentes."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
NS = "f3552374-a1f2-4356-848e-196002525837"
COS = ("Grepsa", "Menorca de Publicidad, S_A_", "Ibiza Publicidad, S_A_", "Malla Publicidad")


def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(n):
    return "[" + n.replace("]", "]]") + "]"


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    for co in COS:
        ns = f"{co}$No_ Series Line${NS}"
        print("\n========", co, "V-FAC / V-FAC+")
        cur.execute(
            f"""
            SELECT RTRIM([Series Code]), [Line No_], [Starting Date], RTRIM([Starting No_]),
                   RTRIM([Ending No_]), RTRIM([Last No_ Used]), [Open], [Increment-by No_],
                   [Last Date Used], RTRIM([Warning No_])
            FROM {br(ns)}
            WHERE RTRIM([Series Code]) IN ('V-FAC','V-FAC+')
            ORDER BY [Series Code], [Starting Date], [Line No_]
            """
        )
        rows = cur.fetchall()
        print("lineas", len(rows))
        for r in rows:
            print(" | ".join("" if v is None else str(v).strip() for v in r))

        nss = f"{co}$No_ Series Line Sales${NS}"
        print(" -- No_ Series Line Sales")
        cur.execute(
            f"""
            SELECT RTRIM([Series Code]), [Line No_], [Starting Date], RTRIM([Starting No_]),
                   RTRIM([Ending No_]), RTRIM([Last No_ Used]), [Open], [Last Date Used]
            FROM {br(nss)}
            WHERE RTRIM([Series Code]) IN ('V-FAC','V-FAC+')
            ORDER BY [Series Code], [Starting Date], [Line No_]
            """
        )
        for r in cur.fetchall():
            print("  S", " | ".join("" if v is None else str(v).strip() for v in r))

        sh = f"{co}$Sales Header${APP}"
        # ultimos borradores de factura (tipo 2) y el maximo numero
        cur.execute(
            f"""
            SELECT TOP 5 RTRIM([No_]), [Posting Date]
            FROM {br(sh)}
            WHERE [Document Type]=2
            ORDER BY [No_] DESC
            """
        )
        print(" ultimos borradores factura:")
        for r in cur.fetchall():
            print("  ", " | ".join("" if v is None else str(v).strip() for v in r))
    cn.close()


if __name__ == "__main__":
    main()
