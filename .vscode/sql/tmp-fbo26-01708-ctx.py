# -*- coding: utf-8 -*-
"""Contexto de FBO26-01708: venta Malla, contrato y recursos IB/MP parecidos."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA = "Ibiza Publicidad, S_A_"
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


def br(n):
    return "[" + n.replace("]", "]]") + "]"


def show(cur, title, sql, params=()):
    print("\n===", title, "===")
    cur.execute(sql, params)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print("filas", len(rows))
    print(" | ".join(cols))
    for r in rows[:40]:
        print(" | ".join("" if v is None else str(v).strip() for v in r))
    if len(rows) > 40:
        print("...", len(rows) - 40, "mas")


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    prod = f"Producción${EXT}"
    emp = f"Empresa Origen${EXT}"
    norig = f"Nº En Empresa origen${EXT}"
    tipo = f"Tipo Recurso${EXT}"
    npro = f"Nº Proyecto${EXT}"
    ncon = f"Nº Contrato${EXT}"

    si = f"{MALLA}$Sales Invoice Header${APP}"
    sil = f"{MALLA}$Sales Invoice Line${APP}"
    six = f"{MALLA}$Sales Invoice Header${APP}$ext"
    show(
        cur, "VENTA EX26-M8411",
        f"""
        SELECT RTRIM(h.[No_]), RTRIM(h.[Sell-to Customer No_]), RTRIM(h.[Sell-to Customer Name]),
               h.[Posting Date], RTRIM(h.[Order No_]), RTRIM(h.[Your Reference]),
               RTRIM(ISNULL(x.{br(ncon)},'')), RTRIM(ISNULL(x.{br(npro)},''))
        FROM {br(si)} h
        LEFT JOIN {br(six)} x ON x.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='EX26-M8411'
        """,
    )
    show(
        cur, "LINEAS VENTA",
        f"""
        SELECT [Line No_], [Type], RTRIM([No_]), RTRIM([Description]), [Quantity], [Unit Price],
               [Line Amount], RTRIM([Job No_])
        FROM {br(sil)}
        WHERE RTRIM([Document No_])='EX26-M8411'
        ORDER BY [Line No_]
        """,
    )

    sh = f"{MALLA}$Sales Header${APP}"
    sl = f"{MALLA}$Sales Line${APP}"
    shx = f"{MALLA}$Sales Header${APP}$ext"
    show(
        cur, "PEDIDO MPC26-01798",
        f"""
        SELECT RTRIM(h.[No_]), h.[Document Type], RTRIM(h.[Sell-to Customer No_]), RTRIM(h.[Sell-to Customer Name]),
               RTRIM(ISNULL(x.{br(npro)},'')), RTRIM(h.[Your Reference])
        FROM {br(sh)} h
        LEFT JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='MPC26-01798'
        """,
    )
    show(
        cur, "LINEAS PEDIDO",
        f"""
        SELECT [Line No_], [Type], RTRIM([No_]), RTRIM([Description]), [Quantity], [Unit Price],
               [Line Amount], RTRIM([Job No_])
        FROM {br(sl)}
        WHERE RTRIM([Document No_])='MPC26-01798' AND [Document Type]=1
        ORDER BY [Line No_]
        """,
    )

    # recursos parecidos
    for co, like in (
        (MALLA, "IB111080%"),
        (MALLA, "IB1%"),
        (IBIZA, "MP111080%"),
        (MALLA, "111080000019"),
    ):
        rt = f"{co}$Resource${APP}"
        rx = f"{co}$Resource${APP}$ext"
        show(
            cur, f"{co} recursos {like}",
            f"""
            SELECT TOP 15 RTRIM(r.[No_]), RTRIM(r.[Name]),
                   e.{br(prod)}, RTRIM(ISNULL(e.{br(emp)},'')), RTRIM(ISNULL(e.{br(norig)},'')),
                   RTRIM(ISNULL(e.{br(tipo)},'')),
                   RTRIM(r.[Global Dimension 1 Code]), RTRIM(r.[Global Dimension 2 Code])
            FROM {br(rt)} r
            LEFT JOIN {br(rx)} e ON e.[No_]=r.[No_]
            WHERE RTRIM(r.[No_]) LIKE ?
            ORDER BY r.[No_]
            """,
            (like,),
        )

    # un ejemplo real de recurso IB en Malla con empresa Ibiza, para ver el patron
    rt = f"{MALLA}$Resource${APP}"
    rx = f"{MALLA}$Resource${APP}$ext"
    show(
        cur, "EJEMPLOS IB en Malla con origen Ibiza",
        f"""
        SELECT TOP 8 RTRIM(r.[No_]), RTRIM(r.[Name]), RTRIM(r.[Gen_ Prod_ Posting Group]),
               e.{br(prod)}, RTRIM(ISNULL(e.{br(emp)},'')), RTRIM(ISNULL(e.{br(norig)},'')),
               RTRIM(ISNULL(e.{br(tipo)},''))
        FROM {br(rt)} r
        JOIN {br(rx)} e ON e.[No_]=r.[No_]
        WHERE RTRIM(r.[No_]) LIKE 'IB%' AND RTRIM(e.{br(emp)}) LIKE 'Ibiza%'
        ORDER BY r.[No_]
        """,
    )
    cn.close()


if __name__ == "__main__":
    main()
