"""Verifica dimensiones 68* en diario FA / G/L (amortización noviembre) — solo lectura."""
from __future__ import annotations

import os
import sys
from datetime import date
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

ASSETS = [
    "AF-00790", "AF-00794", "AF-00797", "AF-00798", "AF-00799", "AF-00800",
    "AF-00801", "AF-00802", "AF-00803", "AF-00804", "AF-00805", "AF-00806",
    "AF-00807", "AF-00808", "AF-00809", "AF-00810", "AF-00811", "AF-00812",
    "AF-00815", "AF-00816", "AF-00817", "AF-00824", "AF-00828", "AF-00829",
    "AF-00843", "AF-00844", "AF-00846", "AF-00848", "AF-00851",
]
# Noviembre amortización: mes contable habitual
MONTH_YEAR = 2026
MONTH = 11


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


def norm_dim(val) -> str:
    if val is None:
        return ""
    v = str(val).strip()
    if v.replace(".", "", 1).isdigit():
        if "." in v:
            v = v.split(".", 1)[0]
        return v.zfill(4) if v.isdigit() else v
    return v


def main() -> None:
    prefix = ""
    for pat in ("%Malla Publicidad$G_L Entry$%", "%Malla Publicidad$Gen_ Journal Line$%"):
        hit = find_table(pat)
        if hit:
            for marker in ("$G_L Entry$", "$Gen_ Journal Line$", "$Gen. Journal Line$"):
                if marker in hit[1]:
                    prefix = hit[1].split(marker, 1)[0] + "$"
                    break
            if prefix:
                break
    if not prefix:
        raise SystemExit("No empresa Malla Publicidad")

    gl = find_table(f"{prefix}G_L Entry$%")
    gjl = find_table(f"{prefix}Gen_ Journal Line$%") or find_table(f"{prefix}Gen. Journal Line$%")
    fajl = find_table(f"{prefix}FA Journal Line$%")
    dd = find_table(f"{prefix}Default Dimension$%")
    dse = find_table(f"{prefix}Dimension Set Entry$%")
    if not all([gl, gjl, dd, dse]):
        raise SystemExit("Tablas incompletas")

    gl_t, gjl_t, fajl_t, dd_t, dse_t = (
        qid(*gl), qid(*gjl), qid(*fajl) if fajl else None, qid(*dd), qid(*dse)
    )
    print(f"Empresa: {prefix.rstrip('$')}")

    ph = ",".join("?" * len(ASSETS))
    fa_dims_rows = client.query(
        f"SELECT [No_] AS fa, [Dimension Code] AS dim, [Dimension Value Code] AS val "
        f"FROM {dd_t} WHERE [Table ID] = 5600 AND [No_] IN ({ph})",
        tuple(ASSETS),
        max_rows=500,
    )
    fa_by: dict[str, dict[str, str]] = {a: {} for a in ASSETS}
    for r in fa_dims_rows:
        fa_by.setdefault(str(r["fa"]).strip(), {})[str(r["dim"]).strip()] = norm_dim(str(r["val"]))

    def lookup_dimension_set_id(principal: str, zona: str, soporte: str) -> int | None:
        q = f"""
        SELECT TOP 1 d.[Dimension Set ID] AS dset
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
        rows = client.query(q, (principal, zona, soporte), max_rows=5)
        return int(rows[0]["dset"]) if rows else None

    def dims_for_set(dset: int) -> dict[str, str]:
        rows = client.query(
            f"SELECT [Dimension Code] AS dim, [Dimension Value Code] AS val "
            f"FROM {dse_t} WHERE [Dimension Set ID] = ?",
            (dset,),
            max_rows=30,
        )
        return {str(r["dim"]): norm_dim(str(r["val"])) for r in rows}

    d_from = date(MONTH_YEAR, MONTH, 1)
    if MONTH == 12:
        d_to = date(MONTH_YEAR + 1, 1, 1)
    else:
        d_to = date(MONTH_YEAR, MONTH + 1, 1)

    # --- Posted noviembre 68*
    posted = client.query(
        f"""
        SELECT gl.[Entry No_], gl.[Posting Date], gl.[Document No_], gl.[G_L Account No_] AS cuenta,
               gl.[Amount], gl.[Dimension Set ID] AS dset, fa.[FA No_] AS activo
        FROM {gl_t} gl
        LEFT JOIN {qid(*find_table(f'{prefix}FA Ledger Entry$%'))} fa
          ON fa.[G_L Entry No_] IN (
             SELECT TOP 1 gl2.[Entry No_] FROM {gl_t} gl2
             WHERE gl2.[Document No_] = gl.[Document No_]
               AND gl2.[Posting Date] = gl.[Posting Date]
               AND gl2.[G_L Account No_] LIKE N'281%'
          )
        WHERE gl.[Posting Date] >= ? AND gl.[Posting Date] < ?
          AND gl.[G_L Account No_] LIKE N'68%'
          AND gl.[Amount] > 0
        ORDER BY gl.[Posting Date], gl.[Entry No_]
        """,
        (d_from, d_to),
        max_rows=500,
    )
    print(f"\n=== Movimientos 68* contabilizados {MONTH:02d}/{MONTH_YEAR}: {len(posted)} ===")

    # Mejor pareo FA noviembre vía FA Ledger
    fa_t = find_table(f"{prefix}FA Ledger Entry$%")
    fa_dep = []
    if fa_t:
        fa_t_q = qid(*fa_t)
        fa_dep = client.query(
            f"""
            SELECT fa.[FA No_] AS activo, fa.[Posting Date] AS fecha, fa.[Document No_] AS doc,
                   fa.[Dimension Set ID] AS fa_dset, gl281.[Entry No_] AS gl281,
                   gl68.[Entry No_] AS gl68, gl68.[G_L Account No_] AS cuenta68,
                   gl68.[Dimension Set ID] AS gl68_dset, -gl281.[Amount] AS gasto
            FROM {fa_t_q} fa
            INNER JOIN {gl_t} gl281 ON gl281.[Entry No_] = fa.[G_L Entry No_]
            INNER JOIN {gl_t} gl68 ON gl68.[Document No_] = fa.[Document No_]
              AND gl68.[Posting Date] = fa.[Posting Date]
              AND gl68.[Amount] = -gl281.[Amount]
              AND gl68.[G_L Account No_] LIKE N'68%'
            WHERE fa.[FA Posting Type] = 1
              AND fa.[Posting Date] >= ? AND fa.[Posting Date] < ?
              AND fa.[FA No_] IN ({ph})
            ORDER BY fa.[FA No_], fa.[Posting Date]
            """,
            (d_from, d_to, *ASSETS),
            max_rows=200,
        )

    ok = bad = 0
    issues: list[str] = []
    for row in fa_dep:
        fa = str(row["activo"]).strip()
        d = fa_by.get(fa, {})
        p, z, s = d.get("PRINCIPAL", ""), d.get("ZONA", ""), d.get("SOPORTE", "")
        target = lookup_dimension_set_id(p, z, s)
        act = int(row["gl68_dset"] or 0)
        if target is None:
            issues.append(f"  {fa} gl68={row['gl68']}: sin dimset para P={p} Z={z} S={s}")
            bad += 1
            continue
        if act == target:
            ok += 1
        else:
            bad += 1
            got = dims_for_set(act)
            issues.append(
                f"  MAL {fa} entry {row['gl68']} {row['fecha']} cuenta {row['cuenta68']}: "
                f"dset={act} ({got.get('PRINCIPAL')}/{got.get('ZONA')}/{got.get('SOPORTE')}) "
                f"esperado dset={target} ({p}/{z}/{s})"
            )

    print(f"Pareados FA↔68 nov: {len(fa_dep)} | OK dimset: {ok} | Incorrectos: {bad}")

    # --- Diario sin registrar (Gen. Journal Line 68*)
    unposted_gjl = client.query(
        f"""
        SELECT [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
               [Line No_], [Posting Date], [Document No_], [Account No_] AS cuenta,
               [Amount], [Dimension Set ID] AS dset,
               [Shortcut Dimension 3 Code] AS sd3,
               [Shortcut Dimension 4 Code] AS sd4,
               [Shortcut Dimension 5 Code] AS sd5,
               [FA Posting Type], [Depreciation Book Code], [FA Posting Date]
        FROM {gjl_t}
        WHERE [Account No_] LIKE N'68%'
          AND (
              ([Posting Date] >= ? AND [Posting Date] < ?)
              OR ([FA Posting Date] >= ? AND [FA Posting Date] < ?)
          )
        ORDER BY [Journal Template Name], [Journal Batch Name], [Line No_]
        """,
        (d_from, d_to, d_from, d_to),
        max_rows=500,
    )
    print(f"\n=== Líneas Gen. Journal 68* nov {MONTH:02d}/{MONTH_YEAR}: {len(unposted_gjl)} ===")

    unposted_fa = []
    if fajl_t:
        unposted_fa = client.query(
            f"""
            SELECT [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
                   [Line No_], [FA No_] AS activo, [Posting Date], [Document No_] AS doc,
                   [Account No_] AS cuenta, [Amount], [Dimension Set ID] AS dset,
                   [FA Posting Type], [Depreciation Book Code]
            FROM {fajl_t}
            WHERE [FA Posting Type] = 1
              AND [Posting Date] >= ? AND [Posting Date] < ?
            ORDER BY [Journal Template Name], [Journal Batch Name], [Line No_]
            """,
            (d_from, d_to),
            max_rows=500,
        )
        print(f"=== Líneas FA Journal amortización nov: {len(unposted_fa)} ===")

    # También cualquier batch reciente con 68 (sin filtro fecha estricto)
    recent_gjl = client.query(
        f"""
        SELECT TOP 80 [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
               [Line No_], [Posting Date], [Account No_] AS cuenta, [Amount],
               [Dimension Set ID] AS dset, [Shortcut Dimension 3 Code] AS sd3,
               [Shortcut Dimension 4 Code] AS sd4, [Shortcut Dimension 5 Code] AS sd5
        FROM {gjl_t}
        WHERE [Account No_] LIKE N'68%'
        ORDER BY [Journal Template Name], [Journal Batch Name], [Line No_]
        """,
        (),
        max_rows=80,
    )
    if recent_gjl and not unposted_gjl:
        print(f"(Hay {len(recent_gjl)} líneas 68* en diarios — mostrando batches)")
        batches = {(r["tmpl"], r["batch"]) for r in recent_gjl}
        for b in sorted(batches):
            print(f"  batch: {b[0]} / {b[1]}")

    j_ok = j_bad = 0
    j_issues: list[str] = []
    for r in unposted_fa or []:
        fa = str(r.get("activo") or "").strip()
        if fa not in ASSETS and fa.startswith("AF-"):
            pass  # igual comparar
        if not fa:
            continue
        d = fa_by.get(fa, {})
        p, z, s = d.get("PRINCIPAL", ""), d.get("ZONA", ""), d.get("SOPORTE", "")
        target = lookup_dimension_set_id(p, z, s)
        act = int(r["dset"] or 0)
        if target is None:
            j_issues.append(f"  FA journal {fa} L{r['line_no']}: sin dimset esperado P={p} Z={z} S={s}")
            j_bad += 1
        elif act == target:
            j_ok += 1
        else:
            j_bad += 1
            got = dims_for_set(act) if act else {}
            j_issues.append(
                f"  MAL diario FA {fa} {r['tmpl']}/{r['batch']} L{r['line_no']}: "
                f"dset={act} ({got.get('PRINCIPAL')}/{got.get('ZONA')}/{got.get('SOPORTE')}) "
                f"esperado {target} ({p}/{z}/{s})"
            )

    for r in unposted_gjl:
        act = int(r["dset"] or 0)
        sd3, sd4, sd5 = norm_dim(r.get("sd3")), norm_dim(r.get("sd4")), norm_dim(r.get("sd5"))
        j_issues.append(
            f"  GenJnl {r['tmpl']}/{r['batch']} L{r['line_no']} {r['cuenta']} "
            f"dset={act} sd3/4/5={sd3}/{sd4}/{sd5} amt={r['amount']} fecha={r['posting_date']}"
        )

    if j_ok or j_bad:
        print(f"Diario FA amort: OK={j_ok} MAL={j_bad}")

    for line in issues[:50]:
        print(line)
    if len(issues) > 50:
        print(f"  ... y {len(issues) - 50} más")

    if not fa_dep and not unposted_fa and not unposted_gjl:
        print("\nNo hay amort nov en ledger ni líneas 68 en diario con esa fecha.")
        print("Probando también 11/2026...")
    for line in j_issues[:40]:
        print(line)


if __name__ == "__main__":
    main()