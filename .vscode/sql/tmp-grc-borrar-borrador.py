# -*- coding: utf-8 -*-
"""Quita el borrador a medias GRV27-00079 y cierra la línea vieja de la serie de Menorca."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
NS = "f3552374-a1f2-4356-848e-196002525837"
GRE = "Grepsa"
MEN = "Menorca de Publicidad, S_A_"
DOC = "GRV27-00079"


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
        timeout=90, autocommit=False,
    )
    cur = cn.cursor()
    sh = f"{GRE}$Sales Header${APP}"
    cur.execute(
        f"""
        SELECT RTRIM([Posting No_]), RTRIM([Last Posting No_]), RTRIM([No_])
        FROM {br(sh)} WHERE [Document Type]=2 AND RTRIM([No_])=?
        """,
        DOC,
    )
    row = cur.fetchone()
    if not row:
        raise SystemExit("no está el borrador")
    posting, last, _no = (str(row[0] or "").strip(), str(row[1] or "").strip(), row[2])
    if posting or last:
        raise SystemExit(f"tiene nº registro {posting} {last}")

    cle = f"{GRE}$Cust_ Ledger Entry${APP}"
    cur.execute(f"SELECT COUNT(*) FROM {br(cle)} WHERE RTRIM([Document No_])=?", DOC)
    if cur.fetchone()[0]:
        raise SystemExit("tiene movimientos de cliente")

    cur.execute(
        """
        SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME LIKE ? OR TABLE_NAME LIKE ?
        """,
        f"{GRE}$Sales Line$%",
        f"{GRE}$Sales Header$%",
    )
    tables = [r[0] for r in cur.fetchall()]
    for t in tables:
        key = "[Document No_]" if "$Sales Line$" in t else "[No_]"
        cur.execute(
            f"DELETE FROM {br(t)} WHERE [Document Type]=2 AND RTRIM({key})=?",
            DOC,
        )
        print("borradas", t.split("$")[1] + (" ext" if t.endswith("$ext") or t.count("$") > 2 else ""), cur.rowcount)

    # comentarios
    sc = f"{GRE}$Sales Comment Line${APP}"
    cur.execute(
        f"DELETE FROM {br(sc)} WHERE [Document Type]=2 AND RTRIM([No_])=?",
        DOC,
    )
    print("comentarios", cur.rowcount)

    ns = f"{MEN}$No_ Series Line${NS}"
    cur.execute(
        f"""
        UPDATE {br(ns)}
           SET [Open] = 0
         WHERE RTRIM([Series Code])='V-FAC' AND [Line No_]=330000
           AND RTRIM([Last No_ Used])='ME47286' AND [Open]=1
        """
    )
    print("serie vieja cerrada", cur.rowcount)
    if cur.rowcount != 1:
        raise SystemExit("no se cerró la línea de serie")

    cur.execute(
        f"SELECT COUNT(*) FROM {br(sh)} WHERE [Document Type]=2 AND RTRIM([No_])=?",
        DOC,
    )
    if cur.fetchone()[0]:
        raise SystemExit("el borrador sigue")
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
