# -*- coding: utf-8 -*-
"""Compara último número de la serie V-FAC de Menorca con los borradores reales."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
NS = "f3552374-a1f2-4356-848e-196002525837"
MEN = "Menorca de Publicidad, S_A_"
GRE = "Grepsa"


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
    serie = f"{MEN}$No_ Series${NS}"
    cur.execute(
        f"SELECT RTRIM([Code]), [Default Nos_], [Manual Nos_], [Date Order] FROM {br(serie)} WHERE RTRIM([Code]) IN ('V-FAC','V-FAC+')"
    )
    print("SERIE")
    for r in cur.fetchall():
        print(" ", " | ".join(str(v).strip() for v in r))

    ns = f"{MEN}$No_ Series Line${NS}"
    cur.execute(
        f"""
        SELECT [Line No_], [Starting Date], RTRIM([Starting No_]), RTRIM([Last No_ Used]),
               [Implementation], RTRIM([Sequence Name]), [Allow Gaps in Nos_], [Last Date Used]
        FROM {br(ns)}
        WHERE RTRIM([Series Code])='V-FAC' AND [Line No_]>=330000
        ORDER BY [Line No_]
        """
    )
    print("IMPLEMENTACION")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    sh = f"{MEN}$Sales Header${APP}"
    for pref, last in (("ME26", "ME261124"), ("ME27", "ME270005"), ("ME25", "ME251257")):
        cur.execute(
            f"""
            SELECT MAX(RTRIM([No_])), COUNT(*)
            FROM {br(sh)}
            WHERE [Document Type]=2 AND RTRIM([No_]) LIKE ?
            """,
            pref + "%",
        )
        mx, n = cur.fetchone()
        print(f"MAX borrador {pref}: {mx} n={n} serie={last} mayor_que_serie={str(mx).strip() > last if mx else None}")
        # siguiente y si existe
        # no calculo el siguiente en SQL; miro si hay numeros > last
        cur.execute(
            f"""
            SELECT TOP 8 RTRIM([No_]), [Posting Date]
            FROM {br(sh)}
            WHERE [Document Type]=2 AND RTRIM([No_]) > ? AND RTRIM([No_]) LIKE ?
            ORDER BY [No_]
            """,
            last, pref + "%",
        )
        rows = cur.fetchall()
        print("  posteriores a la serie:", len(rows))
        for r in rows:
            print("   ", " | ".join(str(v).strip() for v in r))

    # el siguiente de ME261124 y ME270005
    for nxt in ("ME261125", "ME261126", "ME270006", "ME270007"):
        cur.execute(f"SELECT COUNT(*) FROM {br(sh)} WHERE RTRIM([No_])=?", nxt)
        print("existe", nxt, cur.fetchone()[0])

    # Grepsa por si el fallo está ahí también
    shg = f"{GRE}$Sales Header${APP}"
    nsg = f"{GRE}$No_ Series Line${NS}"
    print("\nGREPSA max vs serie")
    for pref, last in (("GRV26", "GRV26-06534"), ("GRV27", "GRV27-00079")):
        cur.execute(
            f"SELECT MAX(RTRIM([No_])), COUNT(*) FROM {br(shg)} WHERE [Document Type]=2 AND RTRIM([No_]) LIKE ?",
            pref + "%",
        )
        print(pref, cur.fetchone(), "serie", last)
        cur.execute(
            f"""
            SELECT TOP 5 RTRIM([No_]) FROM {br(shg)}
            WHERE [Document Type]=2 AND RTRIM([No_]) > ? AND RTRIM([No_]) LIKE ?
            ORDER BY [No_]
            """,
            last, pref + "%",
        )
        print("  posteriores", [r[0] for r in cur.fetchall()])
    cn.close()


if __name__ == "__main__":
    main()
