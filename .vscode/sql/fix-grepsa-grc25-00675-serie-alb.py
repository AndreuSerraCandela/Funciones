#!/usr/bin/env python3
"""Rellena [Shipping No_ Series] en borradores del contrato Grepsa GRC25-00675 cuando está vacío.

Mismo patrón que GRV26-01061 (nov/2025): serie = Posted Shipment Nos. de configuración ventas (Grepsa: V-ALB).
Por defecto solo informa; use --apply para UPDATE transaccional.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pyodbc

ENV_CANDIDATES = (
    Path(r"C:\Users\Andres\Source\Python\AgenteBc\db.local.env"),
    Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env"),
)

COMP = "Grepsa"
MS = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MAL = "7a7d3479-e693-4f3d-8336-aac424523182"
HDR = f"[{COMP}$Sales Header${MS}]"
HDRE = f"[{COMP}$Sales Header${MS}$ext]"
SETUP = f"[{COMP}$Sales & Receivables Setup${MS}]"
CONTRATO = "GRC25-00675"
COL_CONTRATO = "N\u00ba Contrato$" + MAL
COL_ALBARAN = "Albar\u00e1n$" + MAL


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


def resolve_env() -> dict[str, str]:
    for path in ENV_CANDIDATES:
        if path.is_file():
            return load_env(path)
    raise SystemExit("No db.local.env")


def qident(name: str) -> str:
    return "[" + name.replace("]", "]]") + "]"


def fetch_state(cur: pyodbc.Cursor) -> tuple[str, list[tuple]]:
    cur.execute(f"SELECT RTRIM([Posted Shipment Nos_]) FROM {SETUP}")
    row = cur.fetchone()
    posted_ship = (row[0] or "").strip() if row else ""

    sql = f"""
    SELECT
        h.[Document Type],
        RTRIM(h.[No_]),
        RTRIM(h.[Shipping No_ Series]),
        h.[Invoice],
        h.[Ship],
        ISNULL(e.{qident(COL_ALBARAN)}, 0)
    FROM {HDR} h
    INNER JOIN {HDRE} e
      ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
    WHERE RTRIM(e.{qident(COL_CONTRATO)}) = ?
    ORDER BY h.[Document Type], h.[No_]
    """
    cur.execute(sql, CONTRATO)
    return posted_ship, list(cur.fetchall())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Ejecutar UPDATE (por defecto solo lectura)")
    parser.add_argument("--only", default="", help="Solo este Nº borrador (p. ej. GRV26-01062)")
    args = parser.parse_args()

    env = resolve_env()
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={env['SQL_SERVER']};"
        f"DATABASE={env['SQL_DATABASE']};UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']}",
        autocommit=False,
    )
    cur = conn.cursor()
    posted_ship, rows = fetch_state(cur)

    print(f"Grepsa Posted Shipment Nos. = {posted_ship!r}")
    print(f"Documentos con ext contrato {CONTRATO}: {len(rows)}")
    print("Type|No_|Shipping No_ Series|Invoice|Ship|Ext Albaran")
    targets: list[str] = []
    for r in rows:
        serie = (r[2] or "").strip()
        needs = not serie and (r[4] or r[5])  # Ship o ext Albarán
        print("|".join(str(x) for x in r) + ("  <-- vacía, necesita serie" if needs and not serie else ""))
        if needs and (not args.only or r[1] == args.only):
            targets.append(r[1])

    if not args.apply:
        if targets:
            print(f"\nDry-run: se actualizarían {len(targets)} borrador(es): {', '.join(targets)}")
            print("Re-ejecute con --apply")
        conn.rollback()
        conn.close()
        return 0

    if not posted_ship:
        print("ERROR: Posted Shipment Nos. vacío en configuración ventas Grepsa", file=sys.stderr)
        conn.rollback()
        conn.close()
        return 1
    if not targets:
        print("Nada que actualizar.")
        conn.rollback()
        conn.close()
        return 0

    sql_upd = f"""
    UPDATE h
    SET h.[Shipping No_ Series] = ?
    FROM {HDR} h
    INNER JOIN {HDRE} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
    WHERE RTRIM(e.{qident(COL_CONTRATO)}) = ?
      AND h.[Document Type] = 2
      AND RTRIM(h.[Shipping No_ Series]) = ''
      AND (h.[Ship] = 1 OR ISNULL(e.{qident(COL_ALBARAN)}, 0) = 1)
    """
    params: list = [posted_ship, CONTRATO]
    if args.only:
        sql_upd += " AND RTRIM(h.[No_]) = ?"
        params.append(args.only)
    cur.execute(sql_upd, params)
    print(f"Filas actualizadas: {cur.rowcount}")
    conn.commit()

    _, rows2 = fetch_state(cur)
    print("\n--- Tras fix ---")
    for r in rows2:
        print("|".join(str(x) for x in r))

    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())