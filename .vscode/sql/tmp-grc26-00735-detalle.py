# -*- coding: utf-8 -*-
"""Proyecto, recursos y series de factura de Grepsa y Menorca."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GREPSA = "Grepsa"
MENORCA = "Menorca de Publicidad, S_A_"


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


def show(cur, title, sql, params=()):
    print("\n===", title, "===")
    cur.execute(sql, params)
    rows = cur.fetchall()
    print("filas", len(rows))
    for r in rows[:30]:
        print(" | ".join("" if v is None else str(v).strip() for v in r))


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    emp = f"Empresa Origen${EXT}"
    norig = f"Nº En Empresa origen${EXT}"
    npro = f"Nº Proyecto${EXT}"
    porig = f"Proyecto en empresa Origen${EXT}"
    creada = f"Creada su facturación${EXT}"

    sh = f"{GREPSA}$Sales Header${APP}"
    shx = f"{GREPSA}$Sales Header${APP}$ext"
    sl = f"{GREPSA}$Sales Line${APP}"
    show(
        cur, "CONTRATO",
        f"""
        SELECT RTRIM(h.[No_]), h.[Status], RTRIM(h.[Sell-to Customer No_]), RTRIM(h.[Sell-to Customer Name]),
               h.[Posting Date], RTRIM(ISNULL(x.{br(npro)},'')), x.{br(creada)}
        FROM {br(sh)} h
        LEFT JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='GRC26-00735'
        """,
    )
    show(
        cur, "LINEAS CONTRATO",
        f"""
        SELECT l.[Line No_], l.[Type], RTRIM(l.[No_]), RTRIM(l.[Description]), l.[Quantity], l.[Unit Price],
               l.[Line Amount], RTRIM(l.[Job No_])
        FROM {br(sl)} l
        WHERE RTRIM(l.[Document No_])='GRC26-00735' AND l.[Document Type]=1
        ORDER BY l.[Line No_]
        """,
    )

    # recursos de las lineas
    cur.execute(
        f"SELECT DISTINCT RTRIM([No_]) FROM {br(sl)} WHERE RTRIM([Document No_])='GRC26-00735' AND [Type]=3"
    )
    nos = [r[0] for r in cur.fetchall() if r[0]]
    if nos:
        ph = ",".join("?" * len(nos))
        rt = f"{GREPSA}$Resource${APP}"
        rx = f"{GREPSA}$Resource${APP}$ext"
        show(
            cur, "RECURSOS GREPSA",
            f"""
            SELECT RTRIM(r.[No_]), RTRIM(r.[Name]), RTRIM(ISNULL(e.{br(emp)},'')), RTRIM(ISNULL(e.{br(norig)},''))
            FROM {br(rt)} r LEFT JOIN {br(rx)} e ON e.[No_]=r.[No_]
            WHERE RTRIM(r.[No_]) IN ({ph})
            """,
            nos,
        )

    jt = f"{GREPSA}$Job${APP}"
    jx = f"{GREPSA}$Job${APP}$ext"
    show(
        cur, "PROYECTO GREPSA",
        f"""
        SELECT RTRIM(j.[No_]), RTRIM(j.[Description]), RTRIM(ISNULL(x.{br(emp)},'')), RTRIM(ISNULL(x.{br(porig)},''))
        FROM {br(jt)} j LEFT JOIN {br(jx)} x ON x.[No_]=j.[No_]
        WHERE RTRIM(j.[No_])='PR26-G0881'
        """,
    )

    for co in (GREPSA, MENORCA):
        su = f"{co}$Sales & Receivables Setup${APP}"
        show(
            cur, f"SETUP {co}",
            f"""
            SELECT RTRIM([Invoice Nos_]), RTRIM([Posted Invoice Nos_]), RTRIM([Order Nos_]),
                   RTRIM([Credit Memo Nos_])
            FROM {br(su)}
            """,
        )
    cn.close()


if __name__ == "__main__":
    main()
