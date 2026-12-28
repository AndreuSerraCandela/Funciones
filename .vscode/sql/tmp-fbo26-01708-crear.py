# -*- coding: utf-8 -*-
"""Crea MP111080000019 en Ibiza (espejo del recurso de Malla) y lo pone en FBO26-01708."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA = "Ibiza Publicidad, S_A_"
NUEVO = "MP111080000019"
PLANTILLA = "MP111080000022"
DOC = "FBO26-01708"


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


def columnas(cur, table):
    cur.execute(
        """
        SELECT COLUMN_NAME, DATA_TYPE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
        """,
        table,
    )
    return [(r[0], r[1]) for r in cur.fetchall()]


def copiar(cur, table, col_no, origen, destino):
    cols = columnas(cur, table)
    insert_cols = []
    select_cols = []
    for name, typ in cols:
        if typ == "timestamp":
            continue
        insert_cols.append(br(name))
        if name in ("$systemId",):
            select_cols.append("NEWID()")
        elif name == col_no:
            select_cols.append("?")
        elif name in ("$systemCreatedAt", "$systemModifiedAt"):
            select_cols.append("SYSUTCDATETIME()")
        else:
            select_cols.append(br(name))
    sql = (
        f"INSERT INTO {br(table)} ({', '.join(insert_cols)}) "
        f"SELECT {', '.join(select_cols)} FROM {br(table)} WHERE RTRIM({br(col_no)}) = ?"
    )
    params = [destino, origen]
    cur.execute(sql, params)
    print(table.split("$")[-1] if "$" in table else table, "filas", cur.rowcount)


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90, autocommit=False,
    )
    cur = cn.cursor()
    rt = f"{IBIZA}$Resource${APP}"
    rx = f"{IBIZA}$Resource${APP}$ext"
    ru = f"{IBIZA}$Resource Unit of Measure${APP}"
    dd = f"{IBIZA}$Default Dimension${APP}"
    pl = f"{IBIZA}$Purchase Line${APP}"
    phe = f"{IBIZA}$Purchase Header${APP}$ext"

    cur.execute(f"SELECT COUNT(*) FROM {br(rt)} WHERE RTRIM([No_])=?", NUEVO)
    if cur.fetchone()[0]:
        raise SystemExit("ABORT: el recurso ya existe")

    copiar(cur, rt, "No_", PLANTILLA, NUEVO)
    copiar(cur, rx, "No_", PLANTILLA, NUEVO)
    copiar(cur, ru, "Resource No_", PLANTILLA, NUEVO)
    copiar(cur, dd, "No_", PLANTILLA, NUEVO)

    prod = f"Producción${EXT}"
    emp = f"Empresa Origen${EXT}"
    norig = f"Nº En Empresa origen${EXT}"
    tipo = f"Tipo Recurso${EXT}"
    clave = f"Clave orden${EXT}"
    cur.execute(
        f"""
        UPDATE {br(rt)}
           SET [Name] = 'LONA MEDIANERA',
               [Search Name] = 'LONA MEDIANERA',
               [Global Dimension 1 Code] = 'EXTERIOR',
               [Global Dimension 2 Code] = '120',
               [Vendor No_] = '1',
               [Gen_ Prod_ Posting Group] = 'PRODUCCIÓN',
               [VAT Prod_ Posting Group] = 'GENERAL21',
               [Base Unit of Measure] = 'UNIDAD',
               [Last Date Modified] = CONVERT(datetime, '20261216', 112)
         WHERE RTRIM([No_]) = ?
        """,
        NUEVO,
    )
    print("recurso actualizado", cur.rowcount)
    cur.execute(
        f"""
        UPDATE {br(rx)}
           SET {br(tipo)} = 'MEDIANERA',
               {br(clave)} = '111080000019',
               {br(norig)} = '111080000019',
               {br(emp)} = 'Malla Publicidad',
               {br(prod)} = 0,
               [Global Dimension 3 Code${EXT}] = '1086',
               [Global Dimension 5 Code${EXT}] = '0108'
         WHERE RTRIM([No_]) = ?
        """,
        NUEVO,
    )
    print("ext actualizada", cur.rowcount)

    for code, value in (
        ("DEPARTAMENTO", "EXTERIOR"),
        ("PRINCIPAL", "1086"),
        ("PROGRAMA", "120"),
        ("SOPORTE", "0108"),
    ):
        cur.execute(
            f"""
            UPDATE {br(dd)}
               SET [Dimension Value Code] = ?
             WHERE [Table ID]=156 AND RTRIM([No_])=? AND RTRIM([Dimension Code])=?
            """,
            value, NUEVO, code,
        )
        print("dim", code, cur.rowcount)

    cur.execute(
        f"""
        UPDATE {br(pl)}
           SET [No_] = ?
         WHERE RTRIM([Document No_]) = ? AND [Line No_] = 10000
           AND RTRIM([No_]) = '111080000019' AND [Type] = 3
        """,
        NUEVO, DOC,
    )
    print("linea", cur.rowcount)
    if cur.rowcount != 1:
        raise SystemExit(f"ABORT linea {cur.rowcount}")

    enproc = f"EnProceso${EXT}"
    cur.execute(
        f"UPDATE {br(phe)} SET {br(enproc)} = 0 WHERE RTRIM([No_])=? AND [Document Type]=2",
        DOC,
    )
    print("en proceso", cur.rowcount)

    cur.execute(
        f"""
        SELECT RTRIM(r.[No_]), RTRIM(r.[Name]), e.{br(prod)}, RTRIM(e.{br(emp)}), RTRIM(e.{br(norig)}),
               RTRIM(e.{br(tipo)})
        FROM {br(rt)} r JOIN {br(rx)} e ON e.[No_]=r.[No_]
        WHERE RTRIM(r.[No_])=?
        """,
        NUEVO,
    )
    print("FICHA", " | ".join(str(v).strip() for v in cur.fetchone()))
    cur.execute(
        f"SELECT RTRIM([No_]), [Line Amount] FROM {br(pl)} WHERE RTRIM([Document No_])=? AND [Line No_]=10000",
        DOC,
    )
    print("LINEA", " | ".join(str(v).strip() for v in cur.fetchone()))
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
