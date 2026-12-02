"""Solo lectura: genera sentencias UPDATE para mov. 68* 2026 (no ejecuta)."""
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
YEAR = 2026


def find_table(pattern_sub: str, *, allow_ext: bool = False) -> tuple[str, str] | None:
    ext_filter = "" if allow_ext else " AND TABLE_NAME NOT LIKE '%$ext' "
    rows = client.query(
        "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
        f"WHERE TABLE_NAME LIKE ?{ext_filter}"
        "ORDER BY TABLE_NAME",
        (pattern_sub,),
        max_rows=10,
    )
    return (str(rows[0]["TABLE_SCHEMA"]), str(rows[0]["TABLE_NAME"])) if rows else None


def find_gl_entry_ext(gl_schema: str, gl_name: str) -> tuple[str, str] | None:
    ext_name = gl_name + "$ext"
    rows = client.query(
        "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
        "WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?",
        (gl_schema, ext_name),
        max_rows=1,
    )
    if rows:
        return str(rows[0]["TABLE_SCHEMA"]), str(rows[0]["TABLE_NAME"])
    rows = client.query(
        "SELECT TABLE_SCHEMA, TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
        "WHERE TABLE_NAME LIKE ? ORDER BY TABLE_NAME",
        (gl_name + "$ext",),
        max_rows=5,
    )
    return (str(rows[0]["TABLE_SCHEMA"]), str(rows[0]["TABLE_NAME"])) if rows else None


def qid(schema: str, table: str) -> str:
    return f"[{schema.replace(']', ']]')}].[{table.replace(']', ']]')}]"


def pick_company_prefix() -> str:
    for pat, marker in (
        ("%Malla Publicidad$G_L Entry$%", "$G_L Entry$"),
        ("%Malla Publicidad$G/L Entry$%", "$G/L Entry$"),
    ):
        hit = find_table(pat)
        if hit:
            return hit[1].split(marker, 1)[0] + "$"
    raise SystemExit("No G/L Entry")


def norm_dim(val: str | None) -> str:
    if val is None:
        return ""
    v = str(val).strip()
    if not v:
        return ""
    if v.replace(".", "", 1).isdigit():
        if "." in v:
            v = v.split(".", 1)[0]
        return v.zfill(4) if v.isdigit() else v
    return v


def sql_str(val: str) -> str:
    return "N'" + val.replace("'", "''") + "'"


def dims_for_set(client: SqlReadOnlyClient, dse_t: str, dset: int) -> dict[str, str]:
    rows = client.query(
        f"SELECT [Dimension Code] AS dim, [Dimension Value Code] AS val "
        f"FROM {dse_t} WHERE [Dimension Set ID] = ?",
        (dset,),
        max_rows=30,
    )
    return {str(r["dim"]): norm_dim(str(r["val"])) for r in rows}


def lookup_dimension_set_id(dse_t: str, principal: str, zona: str, soporte: str) -> int | None:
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


def main() -> None:
    prefix = pick_company_prefix()
    gl = find_table(f"{prefix}G_L Entry$%") or find_table(f"{prefix}G/L Entry$%")
    dse = find_table(f"{prefix}Dimension Set Entry$%")
    dd = find_table(f"{prefix}Default Dimension$%")
    fa_led = find_table(f"{prefix}FA Ledger Entry$%")
    if not all([gl, dse, dd, fa_led]):
        raise SystemExit("Tablas incompletas")

    gl_t, dse_t, dd_t, fa_t = qid(*gl), qid(*dse), qid(*dd), qid(*fa_led)
    gl_schema, gl_name = gl
    gl_ext = find_gl_entry_ext(gl_schema, gl_name)
    gl_ext_t = qid(*gl_ext) if gl_ext else None

    def dim_columns_for(schema: str, table: str) -> list[str]:
        rows = client.query(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA=? AND TABLE_NAME=? "
            "AND (COLUMN_NAME LIKE '%Dimension%' OR COLUMN_NAME LIKE '%dimensi%') "
            "ORDER BY ORDINAL_POSITION",
            (schema, table),
            max_rows=80,
        )
        return [str(c["COLUMN_NAME"]) for c in rows]

    col_names = dim_columns_for(gl_schema, gl_name)
    ext_col_names = dim_columns_for(gl_ext[0], gl_ext[1]) if gl_ext else []
    if gl_ext:
        ext_all_cols = client.query(
            "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
            "WHERE TABLE_SCHEMA=? AND TABLE_NAME=? ORDER BY ORDINAL_POSITION",
            (gl_ext[0], gl_ext[1]),
            max_rows=500,
        )
        ext_all_names = [str(c["COLUMN_NAME"]) for c in ext_all_cols]
        for cn in ext_all_names:
            if "Dimension" in cn and cn not in ext_col_names:
                ext_col_names.append(cn)

    def pick_shortcut(col_names_src: list[str], n: int) -> str | None:
        candidates = [
            f"Shortcut Dimension {n} Code",
            f"Global Dimension {n} Code",
        ]
        for cand in candidates:
            if cand in col_names_src:
                return cand
            for c in col_names_src:
                # Campos de extensión en SQL: "Global Dimension 3 Code$<guid>"
                if c == cand or c.startswith(cand + "$"):
                    return c
        for c in col_names_src:
            if c.endswith(f" {n} Code") and "Dimension" in c:
                return c
            if f"Dimension {n} Code" in c:
                return c
        return None

    sc3_main = pick_shortcut(col_names, 3)
    sc4_main = pick_shortcut(col_names, 4)
    sc5_main = pick_shortcut(col_names, 5)
    sc3_ext = pick_shortcut(ext_col_names, 3) if gl_ext else None
    sc4_ext = pick_shortcut(ext_col_names, 4) if gl_ext else None
    sc5_ext = pick_shortcut(ext_col_names, 5) if gl_ext else None
    sc3 = sc3_ext or sc3_main
    sc4 = sc4_ext or sc4_main
    sc5 = sc5_ext or sc5_main
    sc3_on_ext = sc3_ext is not None and sc3 == sc3_ext
    sc4_on_ext = sc4_ext is not None and sc4 == sc4_ext
    sc5_on_ext = sc5_ext is not None and sc5 == sc5_ext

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

    d_from = date(YEAR, 1, 1)
    d_to = date(YEAR + 1, 1, 1)

    fa_dep_q = f"""
    SELECT fa.[Entry No_] AS fa_ledger_entry,
           fa.[FA No_] AS activo,
           fa.[Posting Date] AS fecha,
           fa.[Document No_] AS documento,
           fa.[Dimension Set ID] AS fa_dimset,
           gl281.[Entry No_] AS gl_accum_entry,
           gl281.[Amount] AS importe_acumulado
    FROM {fa_t} fa
    INNER JOIN {gl_t} gl281 ON gl281.[Entry No_] = fa.[G_L Entry No_]
    WHERE fa.[FA Posting Type] = 1
      AND fa.[FA No_] IN ({ph})
      AND fa.[Posting Date] >= ? AND fa.[Posting Date] < ?
    ORDER BY fa.[FA No_], fa.[Posting Date], fa.[Entry No_]
    """
    dep_rows = client.query(fa_dep_q, (*ASSETS, d_from, d_to), max_rows=10000)

    sd_cols_sql = ""
    if sc3_main:
        sd_cols_sql += f", gl.[{sc3_main}] AS sd3"
    if sc4_main:
        sd_cols_sql += f", gl.[{sc4_main}] AS sd4"
    if sc5_main:
        sd_cols_sql += f", gl.[{sc5_main}] AS sd5"

    gl68_q = f"""
    SELECT gl.[Entry No_] AS entry_no,
           gl.[Posting Date] AS fecha,
           gl.[Document No_] AS documento,
           gl.[G_L Account No_] AS cuenta,
           gl.[Amount] AS importe,
           gl.[Dimension Set ID] AS dimension_set_id
           {sd_cols_sql}
    FROM {gl_t} gl
    WHERE gl.[Posting Date] >= ? AND gl.[Posting Date] < ?
      AND gl.[G_L Account No_] LIKE N'68%'
      AND gl.[Amount] > 0
    """
    gl68_rows = client.query(gl68_q, (d_from, d_to), max_rows=10000)

    gl68_by_key: dict[tuple, list[dict]] = {}
    for r in gl68_rows:
        key = (
            str(r["documento"] or "").strip(),
            r["fecha"],
            round(float(r["importe"] or 0), 2),
        )
        gl68_by_key.setdefault(key, []).append(dict(r))

    used: set[int] = set()

    def pick_gl68(gl_accum_entry: int, documento: str, fecha, importe_acum: float) -> dict | None:
        importe_gasto = round(-float(importe_acum or 0), 2)
        if importe_gasto <= 0:
            return None
        key = (documento.strip(), fecha, importe_gasto)
        options = [
            o for o in gl68_by_key.get(key, [])
            if int(o["entry_no"]) not in used
        ]
        if not options:
            return None
        best = min(options, key=lambda o: (abs(int(o["entry_no"]) - gl_accum_entry), int(o["entry_no"])))
        used.add(int(best["entry_no"]))
        return best

    dset_dims_cache: dict[int, dict[str, str]] = {}

    def dset_dims(dset: int) -> dict[str, str]:
        if dset not in dset_dims_cache:
            dset_dims_cache[dset] = dims_for_set(client, dse_t, dset)
        return dset_dims_cache[dset]

    lines: list[str] = [
        "-- Actualizar dimensiones en movimientos 68* (amortización) año 2026 — 29 activos AF",
        f"-- Empresa: {prefix.rstrip('$')}",
        f"-- Base: {os.environ.get('SQL_DATABASE', 'Malla2009')} @ 192.168.10.190",
        f"-- Tabla mov. contables: {gl_name}",
        f"-- Atajos dim. 3/4/5 (PRINCIPAL/ZONA/SOPORTE): "
        + (gl_ext[1] if gl_ext else "(sin tabla $ext)"),
        "--",
        "-- [Dimension Set ID] en tabla base; Global/Shortcut Dimension 3–5 en $ext si aplica.",
        "-- Destino: [Dimension Set ID] de Dimension Set Entry con tripleta PRINCIPAL/ZONA/SOPORTE",
        "--         de Default Dimension (tabla 5600, ficha del activo).",
        "-- Referencia: FA Ledger solo para parear cada mov. 68 con su amortización.",
        "--",
        "-- SOLO REVISIÓN — no ejecutar sin backup. Sustituir ROLLBACK por COMMIT si procede.",
        "",
        "/* --- Vista previa (solo lectura) ---",
        f"SELECT fa.[FA No_], fa.[Posting Date], fa.[Document No_],",
        f"       fa.[Dimension Set ID] AS dimset_objetivo_fa,",
        f"       gl68.[Entry No_] AS mov_68, gl68.[Dimension Set ID] AS dimset_actual_68",
        f"FROM {fa_t} fa",
        f"INNER JOIN {gl_t} gl281 ON gl281.[Entry No_] = fa.[G_L Entry No_]",
        f"INNER JOIN {gl_t} gl68 ON gl68.[Document No_] = fa.[Document No_]",
        f"  AND gl68.[Posting Date] = fa.[Posting Date]",
        f"  AND gl68.[Amount] = -gl281.[Amount]",
        f"  AND gl68.[G_L Account No_] LIKE N'68%'",
        f"WHERE fa.[FA Posting Type] = 1",
        f"  AND fa.[Posting Date] >= '{d_from}' AND fa.[Posting Date] < '{d_to}'",
        f"  AND fa.[FA No_] LIKE N'AF-%'",
        f"ORDER BY fa.[FA No_], fa.[Posting Date];",
        "*/",
        "",
        "BEGIN TRANSACTION;",
        "",
    ]

    n_upd = n_skip = n_missing_dset = n_missing_ficha_dset = n_ok = 0
    for row in dep_rows:
        fa = str(row["activo"]).strip()
        gl68 = pick_gl68(
            int(row["gl_accum_entry"]),
            str(row["documento"] or ""),
            row["fecha"],
            float(row["importe_acumulado"] or 0),
        )
        if not gl68:
            n_skip += 1
            lines.append(
                f"-- SIN PAREJA 68: FA={fa} fecha={row['fecha']} doc={row['documento']} "
                f"GL281={row['gl_accum_entry']}"
            )
            continue

        d = fa_by.get(fa, {})
        p_card, z_card, s_card = (
            d.get("PRINCIPAL", ""),
            d.get("ZONA", ""),
            d.get("SOPORTE", ""),
        )
        fa_dset = int(row["fa_dimset"] or 0)
        dset_ficha = lookup_dimension_set_id(dse_t, p_card, z_card, s_card)
        if dset_ficha is None:
            n_missing_ficha_dset += 1
            lines.append(
                f"-- SIN DIMENSION SET para tripleta ficha: FA={fa} GL68={gl68['entry_no']} "
                f"P={p_card} Z={z_card} S={s_card}"
            )
            continue

        dset = dset_ficha
        eno = int(gl68["entry_no"])
        act_dset = int(gl68["dimension_set_id"] or 0)
        in_set = dset_dims(dset)
        p_set, z_set, s_set = (
            in_set.get("PRINCIPAL", ""),
            in_set.get("ZONA", ""),
            in_set.get("SOPORTE", ""),
        )

        if act_dset == dset:
            n_ok += 1
            lines.append(
                f"-- OK: Entry {eno} AF={fa} ya dimset={dset} "
                f"({p_set}/{z_set}/{s_set})"
            )
            continue

        n_upd += 1
        set_parts = [f"[Dimension Set ID] = {dset}"]
        set_parts_ext: list[str] = []
        if sc3 and not sc3_on_ext:
            set_parts.append(f"[{sc3}] = {sql_str(p_card)}")
        elif sc3 and sc3_on_ext:
            set_parts_ext.append(f"[{sc3}] = {sql_str(p_card)}")
        if sc4 and not sc4_on_ext:
            set_parts.append(f"[{sc4}] = {sql_str(z_card)}")
        elif sc4 and sc4_on_ext:
            set_parts_ext.append(f"[{sc4}] = {sql_str(z_card)}")
        if sc5 and not sc5_on_ext:
            set_parts.append(f"[{sc5}] = {sql_str(s_card)}")
        elif sc5 and sc5_on_ext:
            set_parts_ext.append(f"[{sc5}] = {sql_str(s_card)}")

        lines.append(
            f"-- FA={fa} | doc={row['documento']} | fecha={row['fecha']} | cuenta 68={gl68['cuenta']}"
        )
        lines.append(
            f"--   Tripleta ficha: PRINCIPAL={p_card} ZONA={z_card} SOPORTE={s_card} "
            f"| dimset objetivo={dset} ({p_set}/{z_set}/{s_set})"
        )
        if fa_dset and fa_dset != dset:
            fa_in = dset_dims(fa_dset)
            lines.append(
                f"--   (FA Ledger tenía dimset={fa_dset}: "
                f"{fa_in.get('PRINCIPAL','')}/{fa_in.get('ZONA','')}/{fa_in.get('SOPORTE','')})"
            )
        lines.append(f"--   GL68 actual dimset={act_dset}")
        lines.append(
            f"UPDATE {gl_t}\n   SET {', '.join(set_parts)}\n"
            f" WHERE [Entry No_] = {eno};"
        )
        if set_parts_ext and gl_ext_t:
            lines.append(
                f"UPDATE {gl_ext_t}\n   SET {', '.join(set_parts_ext)}\n"
                f" WHERE [Entry No_] = {eno};"
            )
        lines.append("")

    lines.extend(
        [
            "-- Opcional: revisar antes de COMMIT",
            f"-- Movimientos a actualizar: {n_upd}",
            f"-- Ya correctos: {n_ok}",
            f"-- Sin pareja 68: {n_skip}",
            f"-- Sin tripleta en Dimension Set Entry: {n_missing_ficha_dset}",
            "",
            "ROLLBACK TRANSACTION; -- cambiar a COMMIT cuando esté validado",
            "",
        ]
    )

    out = Path(__file__).resolve().parent / "update-gl68-dimensiones-amort-2026.sql"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Written: {out}")
    print(f"updates={n_upd} skip={n_skip} no_dset={n_missing_dset}")


if __name__ == "__main__":
    main()