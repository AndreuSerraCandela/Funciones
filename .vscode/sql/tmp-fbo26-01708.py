# -*- coding: utf-8 -*-
"""Factura de compra FBO26-01708 en Ibiza: cabecera, líneas y recursos."""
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
    for r in rows:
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
    ph = f"{IBIZA}$Purchase Header${APP}"
    pl = f"{IBIZA}$Purchase Line${APP}"
    phe = f"{IBIZA}$Purchase Header${APP}$ext"
    ple = f"{IBIZA}$Purchase Line${APP}$ext"
    ncon = f"Nº Contrato${EXT}"
    npro = f"Nº Proyecto${EXT}"
    nconv = f"Nº Contrato Venta${EXT}"
    nlin = f"No linea proyecto${EXT}"
    corig = f"Contrato Origen${EXT}"

    print("\n=== COLUMNAS EXT CABECERA ===")
    cur.execute(
        f"""
        SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ?
          AND (COLUMN_NAME LIKE '%Contrato%' OR COLUMN_NAME LIKE '%Proyecto%' OR COLUMN_NAME LIKE '%Vendor Invoice%')
        ORDER BY COLUMN_NAME
        """,
        phe,
    )
    for r in cur.fetchall():
        print(r[0])

    show(
        cur,
        "CABECERA",
        f"""
        SELECT h.[Document Type], RTRIM(h.[No_]) AS Doc, RTRIM(h.[Buy-from Vendor No_]) AS Prov,
               RTRIM(h.[Pay-to Name]) AS Nombre, h.[Posting Date], RTRIM(h.[Vendor Invoice No_]) AS FraProv,
               RTRIM(h.[Your Reference]) AS Ref, RTRIM(h.[Posting Description]) AS DescPost,
               RTRIM(h.[Posting No_]) AS PostingNo, RTRIM(h.[Last Posting No_]) AS LastPost
        FROM {br(ph)} h
        WHERE RTRIM(h.[No_])='FBO26-01708'
        """,
    )
    show(
        cur,
        "LINEAS",
        f"""
        SELECT l.[Line No_], l.[Type], RTRIM(l.[No_]) AS Recurso, RTRIM(l.[Description]) AS Descripcion,
               l.[Quantity], l.[Direct Unit Cost], l.[Line Amount], RTRIM(l.[Job No_]) AS Proyecto,
               x.{br(nlin)} AS LineaProy, RTRIM(ISNULL(x.{br(corig)},'')) AS ContratoOrigen
        FROM {br(pl)} l
        LEFT JOIN {br(ple)} x ON x.[Document Type]=l.[Document Type]
          AND x.[Document No_]=l.[Document No_] AND x.[Line No_]=l.[Line No_]
        WHERE RTRIM(l.[Document No_])='FBO26-01708'
        ORDER BY l.[Line No_]
        """,
    )

    # recursos de la factura en Ibiza y en Malla
    cur.execute(
        f"SELECT DISTINCT RTRIM([No_]) FROM {br(pl)} WHERE RTRIM([Document No_])='FBO26-01708' AND [Type]=3"
    )
    nos = [r[0] for r in cur.fetchall()]
    print("\nrecursos linea", nos)
    for co in (IBIZA, MALLA):
        rt = f"{co}$Resource${APP}"
        rx = f"{co}$Resource${APP}$ext"
        prod = f"Producción${EXT}"
        emp = f"Empresa Origen${EXT}"
        norig = f"Nº En Empresa origen${EXT}"
        if not nos:
            continue
        phold = ",".join("?" for _ in nos)
        show(
            cur,
            f"RECURSO en {co}",
            f"""
            SELECT RTRIM(r.[No_]) AS No, RTRIM(r.[Name]) AS Nombre,
                   RTRIM(r.[Gen_ Prod_ Posting Group]) AS GPPG, RTRIM(r.[VAT Prod_ Posting Group]) AS VAT,
                   RTRIM(r.[Base Unit of Measure]) AS Ud,
                   RTRIM(r.[Global Dimension 1 Code]) AS D1, RTRIM(r.[Global Dimension 2 Code]) AS D2,
                   e.{br(prod)} AS Prod, RTRIM(ISNULL(e.{br(emp)},'')) AS EmpOrig,
                   RTRIM(ISNULL(e.{br(norig)},'')) AS NoOrig
            FROM {br(rt)} r
            LEFT JOIN {br(rx)} e ON e.[No_]=r.[No_]
            WHERE RTRIM(r.[No_]) IN ({phold})
            """,
            nos,
        )
    cn.close()


if __name__ == "__main__":
    main()
