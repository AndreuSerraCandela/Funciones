#!/usr/bin/env python3
"""Repara ME261034/ME261037 Menorca: quitar marca albarán y copiar líneas del contrato."""

from __future__ import annotations

import os
import uuid
from pathlib import Path

import pyodbc

ENV = Path(__file__).resolve().parent.parent / "db.local.env"

COMP = "Menorca de Publicidad, S_A_"
MS = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MAL = "7a7d3479-e693-4f3d-8336-aac424523182"
HDR = f"[{COMP}$Sales Header${MS}]"
HDRE = f"[{COMP}$Sales Header${MS}$ext]"
LINE = f"[{COMP}$Sales Line${MS}]"
LINEE = f"[{COMP}$Sales Line${MS}$ext]"

PAIRS = [
    ("ME261034", "MHC26-00373"),
    ("ME261037", "MHC26-00365"),
]

COL_ALBARAN = "Albar" + "\xe1" + "n$" + MAL


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def qident(name: str) -> str:
    return "[" + name.replace("]", "]]") + "]"


def table_columns(cur: pyodbc.Cursor, table: str) -> list[str]:
    cur.execute(
        """
        SELECT c.name
        FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND c.is_computed = 0
        ORDER BY c.column_id
        """,
        table,
    )
    skip = {
        "timestamp",
        "$systemId",
        "$systemCreatedAt",
        "$systemCreatedBy",
        "$systemModifiedAt",
        "$systemModifiedBy",
    }
    return [r[0] for r in cur.fetchall() if r[0] not in skip]


def copy_lines(
    cur: pyodbc.Cursor,
    cols: list[str],
    doc_inv: str,
    doc_ord: str,
) -> int:
    cur.execute(
        f"SELECT COUNT(*) FROM {LINE} WHERE [Document Type]=2 AND [Document No_]=?",
        doc_inv,
    )
    if cur.fetchone()[0]:
        raise RuntimeError(f"{doc_inv} ya tiene líneas; abortar.")
    cur.execute(
        f"SELECT COUNT(*) FROM {LINE} WHERE [Document Type]=1 AND [Document No_]=?",
        doc_ord,
    )
    n_src = cur.fetchone()[0]
    if not n_src:
        raise RuntimeError(f"Contrato {doc_ord} sin líneas.")

    src_cols = ", ".join(qident(c) for c in cols)
    sel_cols = []
    for c in cols:
        if c == "Document Type":
            sel_cols.append("2")
        elif c == "Document No_":
            sel_cols.append("?")
        elif c in ("Qty_ to Invoice", "Qty_ to Ship"):
            sel_cols.append(qident("Quantity"))
        elif c == "Quantity Shipped":
            sel_cols.append("0")
        elif c == "Shipped Not Invoiced":
            sel_cols.append("0")
        elif c == "Outstanding Quantity":
            sel_cols.append(qident("Quantity"))
        elif c == "Outstanding Amount (LCY)":
            sel_cols.append(qident("Line Amount"))
        else:
            sel_cols.append(f"src.{qident(c)}")

    sql = (
        f"INSERT INTO {LINE} ({src_cols}) "
        f"SELECT {', '.join(sel_cols)} FROM {LINE} AS src "
        f"WHERE src.[Document Type]=1 AND src.[Document No_]=?"
    )
    cur.execute(sql, doc_inv, doc_ord)
    return n_src


def copy_line_ext(cur: pyodbc.Cursor, doc_inv: str, doc_ord: str) -> None:
    ext_table = f"{COMP}$Sales Line${MS}$ext"
    cols = table_columns(cur, ext_table)
    if not cols:
        return
    src_cols = ", ".join(qident(c) for c in cols)
    sel_cols = []
    for c in cols:
        if c == "Document Type":
            sel_cols.append("2")
        elif c == "Document No_":
            sel_cols.append("?")
        else:
            sel_cols.append(f"src.{qident(c)}")
    sql = (
        f"INSERT INTO {LINEE} ({src_cols}) "
        f"SELECT {', '.join(sel_cols)} FROM {LINEE} AS src "
        f"WHERE src.[Document Type]=1 AND src.[Document No_]=?"
    )
    cur.execute(sql, doc_inv, doc_ord)


def fix_headers(cur: pyodbc.Cursor, doc_inv: str) -> None:
    cur.execute(
        f"UPDATE {HDR} SET [Invoice]=1, [Ship]=1, [Shipping No_]='' "
        f"WHERE [Document Type]=2 AND [No_]=?",
        doc_inv,
    )
    cur.execute(
        f"UPDATE {HDRE} SET {qident(COL_ALBARAN)}=0 "
        f"WHERE [Document Type]=2 AND [No_]=?",
        doc_inv,
    )


def new_system_ids(cur: pyodbc.Cursor, doc_inv: str) -> None:
    cur.execute(
        f"SELECT [Line No_] FROM {LINE} WHERE [Document Type]=2 AND [Document No_]=?",
        doc_inv,
    )
    for (line_no,) in cur.fetchall():
        sid = str(uuid.uuid4())
        cur.execute(
            f"UPDATE {LINE} SET {qident('$systemId')}=?, {qident('$systemCreatedAt')}=GETDATE(), "
            f"{qident('$systemModifiedAt')}=GETDATE() "
            f"WHERE [Document Type]=2 AND [Document No_]=? AND [Line No_]=?",
            sid,
            doc_inv,
            line_no,
        )


def main() -> None:
    env = load_env(ENV)
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={env['SQL_SERVER']};"
        f"DATABASE={env['SQL_DATABASE']};UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']}",
        autocommit=False,
    )
    try:
        cur = conn.cursor()
        line_table = f"{COMP}$Sales Line${MS}"
        cols = table_columns(cur, line_table)
        for inv, ord_no in PAIRS:
            fix_headers(cur, inv)
            n = copy_lines(cur, cols, inv, ord_no)
            copy_line_ext(cur, inv, ord_no)
            new_system_ids(cur, inv)
            print(f"OK {inv} <- {ord_no}: {n} linea(s), cabecera factura (no albaran)")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()