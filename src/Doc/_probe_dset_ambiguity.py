"""Solo lectura: ¿misma tripleta 3-5 con varios Dimension Set ID?"""
from __future__ import annotations

import os
import sys
from pathlib import Path

AGENTEBC = Path(r"C:\Users\Andres\Source\Python\AgenteBc")
sys.path.insert(0, str(AGENTEBC / "src"))

from dotenv import load_dotenv

load_dotenv(AGENTEBC / ".env")
os.environ.setdefault("AGENTEBC_SQL_ENV_FILE", str(AGENTEBC / "db.local.env"))

from agentebc.config import Settings, _legacy_sql_connection_string  # noqa: E402
from agentebc.sql_reader import SqlReadOnlyClient  # noqa: E402

Settings.load_fresh()
os.environ["SQL_SERVER"] = "192.168.10.190"
client = SqlReadOnlyClient(_legacy_sql_connection_string())


def find_table(pattern_sub: str) -> tuple[str, str] | None:
    rows = client.query(
        "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
        "WHERE TABLE_NAME LIKE ? AND TABLE_NAME NOT LIKE '%$ext' "
        "ORDER BY TABLE_NAME",
        (pattern_sub,),
        max_rows=10,
    )
    return (str(rows[0]["TABLE_SCHEMA"]), str(rows[0]["TABLE_NAME"])) if rows else None


def qid(schema: str, table: str) -> str:
    return f"[{schema.replace(']', ']]')}].[{table.replace(']', ']]')}]"


def main() -> None:
    hit = find_table("%Malla Publicidad$Dimension Set Entry$%")
    if not hit:
        raise SystemExit("no dse")
    prefix = hit[1].split("$Dimension Set Entry$", 1)[0] + "$"
    dse_t = qid(*hit)
    dd = find_table(prefix + "Default Dimension$%")
    fa = find_table(prefix + "FA Ledger Entry$%")
    dd_t = qid(*dd) if dd else None
    fa_t = qid(*fa) if fa else None

    q = f"""
    WITH tri AS (
      SELECT [Dimension Set ID] AS dset,
        MAX(CASE WHEN [Dimension Code] = N'PRINCIPAL' THEN [Dimension Value Code] END) AS p,
        MAX(CASE WHEN [Dimension Code] = N'ZONA' THEN [Dimension Value Code] END) AS z,
        MAX(CASE WHEN [Dimension Code] = N'SOPORTE' THEN [Dimension Value Code] END) AS s
      FROM {dse_t}
      GROUP BY [Dimension Set ID]
      HAVING MAX(CASE WHEN [Dimension Code] = N'PRINCIPAL' THEN [Dimension Value Code] END) IS NOT NULL
    )
    SELECT p, z, s, COUNT(*) AS n_dset, MIN(dset) AS min_id, MAX(dset) AS max_id
    FROM tri
    GROUP BY p, z, s
    HAVING COUNT(*) > 1
    ORDER BY COUNT(*) DESC
    """
    ambig = client.query(q, max_rows=50)
    print(f"Tripletas P/Z/S con mas de un Dimension Set ID: {len(ambig)}")
    for r in ambig[:8]:
        print(dict(r))

    # AF 2026: fa_dimset vs lookup min-count
    if not dd_t or not fa_t:
        return
    ASSETS = (
        "AF-00790", "AF-00828", "AF-00851",
    )
    ph = ",".join("?" * len(ASSETS))
    fa_dims = client.query(
        f"SELECT [No_] AS fa, [Dimension Code] AS dim, [Dimension Value Code] AS val "
        f"FROM {dd_t} WHERE [Table ID] = 5600 AND [No_] IN ({ph})",
        ASSETS,
        max_rows=200,
    )
    fa_by: dict[str, dict[str, str]] = {}
    for row in fa_dims:
        fa_by.setdefault(str(row["fa"]).strip(), {})[str(row["dim"])] = str(row["val"]).strip()

    dep = client.query(
        f"""
        SELECT fa.[FA No_] AS fa, fa.[Dimension Set ID] AS fa_dset
        FROM {fa_t} fa
        WHERE fa.[FA Posting Type] = 1 AND fa.[Posting Date] >= '2026-01-01'
          AND fa.[Posting Date] < '2027-01-01' AND fa.[FA No_] IN ({ph})
        GROUP BY fa.[FA No_], fa.[Dimension Set ID]
        """,
        ASSETS,
        max_rows=100,
    )

    def lookup(p: str, z: str, s: str) -> list[int]:
        q2 = f"""
        SELECT d.[Dimension Set ID] AS dset, COUNT(*) AS n
        FROM {dse_t} d
        WHERE d.[Dimension Set ID] IN (
            SELECT [Dimension Set ID] FROM {dse_t}
            WHERE [Dimension Code] = N'PRINCIPAL' AND [Dimension Value Code] = ?
        )
        AND d.[Dimension Set ID] IN (
            SELECT [Dimension Set ID] FROM {dse_t}
            WHERE [Dimension Code] = N'ZONA' AND [Dimension Value Code] = ?
        )
        AND d.[Dimension Set ID] IN (
            SELECT [Dimension Set ID] FROM {dse_t}
            WHERE [Dimension Code] = N'SOPORTE' AND [Dimension Value Code] = ?
        )
        GROUP BY d.[Dimension Set ID]
        ORDER BY COUNT(*) ASC, d.[Dimension Set ID] ASC
        """
        return [int(x["dset"]) for x in client.query(q2, (p, z, s), max_rows=20)]

    def dims(dset: int) -> dict[str, str]:
        rows = client.query(
            f"SELECT [Dimension Code] AS dim, [Dimension Value Code] AS val "
            f"FROM {dse_t} WHERE [Dimension Set ID] = ? ORDER BY [Dimension Code]",
            (dset,),
            max_rows=30,
        )
        return {str(r["dim"]): str(r["val"]) for r in rows}

    print("\n--- AF dimset vs lookup (muestra activos) ---")
    seen_fa: set[str] = set()
    for row in dep:
        fa = str(row["fa"])
        if fa in seen_fa:
            continue
        seen_fa.add(fa)
        d = fa_by.get(fa, {})
        p, z, s = d.get("PRINCIPAL", ""), d.get("ZONA", ""), d.get("SOPORTE", "")
        ids = lookup(p, z, s)
        fa_d = int(row["fa_dset"])
        pick = ids[0] if ids else None
        print(f"{fa} ficha P/Z/S={p}/{z}/{s}")
        print(f"  candidatos dimset (orden script): {ids[:5]}{'...' if len(ids)>5 else ''}")
        print(f"  FA Ledger dimset={fa_d} dims={dims(fa_d)}")
        if pick and pick != fa_d:
            print(f"  script elige {pick} dims={dims(pick)}")
        if len(ids) > 1:
            print(f"  >> AMBIGUO: {len(ids)} IDs para misma tripleta")


def compare_ids(ids: tuple[int, ...]) -> None:
    hit = find_table("%Malla Publicidad$Dimension Set Entry$%")
    dse_t = qid(*hit)
    for dset in ids:
        rows = client.query(
            f"SELECT [Dimension Code] AS dim, [Dimension Value Code] AS val "
            f"FROM {dse_t} WHERE [Dimension Set ID] = ? ORDER BY [Dimension Code]",
            (dset,),
            max_rows=30,
        )
        print(f"dimset {dset}: " + ", ".join(f"{r['dim']}={r['val']}" for r in rows))


if __name__ == "__main__":
    main()
    print("\n--- Comparar IDs ambiguos (ej. AF-00790) ---")
    compare_ids((22619, 22622))
    dd = find_table("%Malla Publicidad$Default Dimension$%")
    if dd:
        dd_t = qid(*dd)
        rows = client.query(
            f"SELECT [Dimension Code] AS dim, [Dimension Value Code] AS val "
            f"FROM {dd_t} WHERE [Table ID] = 5600 AND [No_] = N'AF-00790'",
            max_rows=20,
        )
        print("Default Dimension AF-00790:", {str(r["dim"]): str(r["val"]) for r in rows})