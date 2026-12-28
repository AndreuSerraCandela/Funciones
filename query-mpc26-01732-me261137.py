#!/usr/bin/env python3
"""Líneas de contrato MPC26-01732 y factura ME261137 (error línea 0 duplicada)."""

from __future__ import annotations

import sys
from pathlib import Path

import pyodbc

ENV_CANDIDATES = (
    Path(r"C:\Users\Andres\Source\Python\AgenteBc\db.local.env"),
    Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env"),
)

MS = "437dbf0e-84ff-417a-965d-ed2bb9650972"
CONTRATO = "MPC26-01732"
FACTURA = "ME261137"


def load_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    fallbacks: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or "=" not in line:
            continue
        if line.startswith("#"):
            body = line.lstrip("#").strip()
            if body and "." in body and body[0].isdigit() and "SQL_SERVER" not in out:
                fallbacks["SQL_SERVER"] = body
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    if out.get("SQL_SERVER", "").lower() == "local" and "SQL_SERVER" in fallbacks:
        out["SQL_SERVER"] = fallbacks["SQL_SERVER"]
    return out


def resolve_env() -> tuple[dict[str, str], Path]:
    for path in ENV_CANDIDATES:
        if path.is_file():
            return load_env(path), path
    raise SystemExit("No db.local.env")


def main() -> int:
    env, env_path = resolve_env()
    user = env.get("SQL_USER", "SA")
    print(f"# env={env_path} server={env.get('SQL_SERVER')} db={env.get('SQL_DATABASE')} user={user}", file=sys.stderr)
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={env['SQL_SERVER']};"
        f"DATABASE={env['SQL_DATABASE']};UID={user};PWD={env['SQL_PASSWORD']}",
    )
    cur = conn.cursor()

    cur.execute(
        """
        SELECT name FROM sys.tables
        WHERE name LIKE '%Sales Line%'
          AND name LIKE ?
        ORDER BY name
        """,
        f"%{MS}%",
    )
    tables = [r[0] for r in cur.fetchall()]
    print(f"# tablas Sales Line (muestra 30): {len(tables)}")
    for t in tables[:30]:
        print(f"  {t}")

    line_tables = [
        t
        for t in tables
        if t.endswith(MS) and "$ext" not in t and "Archive" not in t and "IC " not in t
    ]

    hdr_tables = [
        r[0]
        for r in cur.execute(
            "SELECT name FROM sys.tables WHERE name LIKE ?",
            f"%Sales Header%{MS}",
        ).fetchall()
        if r[0].endswith(MS) and "$ext" not in r[0]
    ]
    mal = "7a7d3479-e693-4f3d-8336-aac424523182"
    col_contrato = "N\u00ba Contrato$" + mal
    col_proy = "N\u00ba Proyecto$" + mal

    # contrato en cualquier empresa
    print("\n=== Búsqueda cabecera contrato MPC26-01732 ===")
    for t in hdr_tables:
        comp = t.split("$")[0]
        try:
            cur.execute(f"SELECT [Document Type], [No_], [Sell-to Customer No_] FROM [{t}] WHERE RTRIM([No_]) = ?", CONTRATO)
            row = cur.fetchone()
        except pyodbc.Error:
            continue
        if row:
            print(comp, row)

    print("\n=== Proyecto PR26-M2488 (Your Reference / External) ===")
    for t in hdr_tables:
        comp = t.split("$")[0]
        try:
            cur.execute(
                f"""
                SELECT TOP 3 [Document Type], [No_], [Your Reference], [External Document No_]
                FROM [{t}]
                WHERE [Your Reference] LIKE '%PR26-M2488%' OR [External Document No_] LIKE '%PR26-M2488%'
                   OR [{col_proy}] LIKE '%M2488%'
                """,
            )
            rows = cur.fetchall()
        except pyodbc.Error:
            continue
        for row in rows:
            print(comp, row)

    for doc in (CONTRATO, FACTURA):
        print(f"\n=== Documento {doc} ===")
        for t in line_tables:
            comp = t.split("$")[0]
            try:
                cur.execute(f"SELECT COUNT(*) FROM [{t}] WHERE RTRIM([No_]) = ?", doc)
                cnt = int(cur.fetchone()[0])
            except pyodbc.Error:
                continue
            if cnt == 0:
                continue
            print(f"{comp}: {cnt} líneas")
            cur.execute(
                f"""
                SELECT [Document Type], [Line No_], [Type], [No_], LEFT([Description], 60)
                FROM [{t}] WHERE RTRIM([No_]) = ?
                ORDER BY [Line No_]
                """,
                doc,
            )
            lines = cur.fetchall()
            line_nos = [r[1] for r in lines]
            dup0 = sum(1 for n in line_nos if n == 0)
            if dup0:
                print(f"  *** {dup0} filas con Line No_=0 ***")
            for row in lines:
                print(" ", row)

    print(f"\n=== Cabeceras con {FACTURA} ===")
    for t in hdr_tables:
        comp = t.split("$")[0]
        try:
            cur.execute(
                f"SELECT TOP 1 [Document Type], [Sell-to Customer No_], [{col_proy}], [{col_contrato}] FROM [{t}] WHERE RTRIM([No_]) = ?",
                FACTURA,
            )
            row = cur.fetchone()
        except pyodbc.Error:
            continue
        if row:
            print(comp, row)

    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())