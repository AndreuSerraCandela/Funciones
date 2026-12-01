#!/usr/bin/env python3
"""Consulta Grepsa: contrato GRC25-00675 y factura GRV26-01062 (+ enlaces y albaranes registrados)."""

from __future__ import annotations

import sys
from pathlib import Path

import pyodbc

ENV_CANDIDATES = (
    Path(r"C:\Users\Andres\Source\Python\AgenteBc\db.local.env"),
    Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env"),
)
OUT = Path(__file__).resolve().parent / "query-grc25-00675-grv26-01062-out.txt"

COMP = "Grepsa"
MS = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MAL = "7a7d3479-e693-4f3d-8336-aac424523182"
HDR = f"[{COMP}$Sales Header${MS}]"
HDRE = f"[{COMP}$Sales Header${MS}$ext]"
SHPT = f"[{COMP}$Sales Shipment Header${MS}]"

CONTRATO = "GRC25-00675"
FACTURA = "GRV26-01062"

COL_CONTRATO = "N\u00ba Contrato$" + MAL
COL_ALBARAN = "Albar\u00e1n$" + MAL
COL_CREADA = "Creada su facturaci\u00f3n$" + MAL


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
    raise SystemExit(f"No se encontró db.local.env en: {', '.join(map(str, ENV_CANDIDATES))}")


def qident(name: str) -> str:
    return "[" + name.replace("]", "]]") + "]"


def main() -> int:
    env, env_path = resolve_env()
    user = env.get("SQL_USER", "SA")
    print(f"# SQL env: {env_path} user={user} server={env.get('SQL_SERVER')}", file=sys.stderr)
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={env['SQL_SERVER']};"
        f"DATABASE={env['SQL_DATABASE']};UID={user};PWD={env['SQL_PASSWORD']}",
    )
    cur = conn.cursor()
    lines: list[str] = []

    sql_docs = f"""
    WITH Docs AS (
        SELECT h.[Document Type], h.[No_]
        FROM {HDR} h
        WHERE RTRIM(h.[No_]) IN (?, ?)
        UNION
        SELECT h.[Document Type], h.[No_]
        FROM {HDR} h
        INNER JOIN {HDRE} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(e.{qident(COL_CONTRATO)}) = ?
    )
    SELECT
        h.[Document Type],
        RTRIM(h.[No_]),
        RTRIM(h.[Sell-to Customer Name]),
        RTRIM(h.[Shipping No_ Series]),
        RTRIM(h.[Shipping No_]),
        RTRIM(h.[Last Shipping No_]),
        h.[Invoice],
        h.[Ship],
        RTRIM(e.{qident(COL_CONTRATO)}),
        e.{qident(COL_ALBARAN)},
        e.{qident(COL_CREADA)}
    FROM Docs d
    INNER JOIN {HDR} h ON h.[Document Type]=d.[Document Type] AND h.[No_]=d.[No_]
    LEFT JOIN {HDRE} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
    ORDER BY h.[Document Type], h.[No_]
    """
    cur.execute(sql_docs, CONTRATO, FACTURA, CONTRATO)
    rows = cur.fetchall()
    lines.append("=== Sales Header (Grepsa) ===")
    lines.append(
        "DocType|No_|Sell-to Customer Name|Shipping No_ Series|Shipping No_|"
        "Last Shipping No_|Invoice|Ship|Ext Contrato|Ext Albaran|Ext Creada facturacion"
    )
    for r in rows:
        lines.append("|".join("" if v is None else str(v).strip() for v in r))

    ship_nos: set[str] = set()
    for r in rows:
        for idx in (4, 5):  # Shipping No_, Last Shipping No_
            v = r[idx]
            if v and str(v).strip():
                ship_nos.add(str(v).strip())
    ship_nos.discard("")

    sql_shpt = f"""
    SELECT RTRIM(sh.[No_]), RTRIM(sh.[Order No_]), RTRIM(sh.[Sell-to Customer Name]),
           sh.[Posting Date], RTRIM(sh.[External Document No_])
    FROM {SHPT} sh
    WHERE RTRIM(sh.[Order No_]) = ?
    """
    params: list = [CONTRATO]
    if ship_nos:
        placeholders = ",".join("?" for _ in ship_nos)
        sql_shpt += f" OR sh.[No_] IN ({placeholders})"
        params.extend(sorted(ship_nos))
    sql_shpt += " ORDER BY sh.[No_]"
    cur.execute(sql_shpt, params)
    shpt = cur.fetchall()
    lines.append("")
    lines.append("=== Posted Sales Shipment Header ===")
    lines.append("No_|Order No_|Sell-to Customer Name|Posting Date|External Document No_")
    for r in shpt:
        lines.append("|".join("" if v is None else str(v).strip() for v in r))

    text = "\n".join(lines) + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(text, end="")
    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())