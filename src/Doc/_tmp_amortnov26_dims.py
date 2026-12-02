"""Comparar dimensiones 68* diario AMORTNOV26 vs ficha AF (pareo por línea 281 adyacente)."""
import os, sys
from pathlib import Path
from collections import defaultdict

AGENTEBC = Path(r"C:\Users\Andres\Source\Python\AgenteBc")
sys.path.insert(0, str(AGENTEBC / "src"))
from dotenv import load_dotenv
load_dotenv(AGENTEBC / ".env")
os.environ.setdefault("AGENTEBC_SQL_ENV_FILE", str(AGENTEBC / "db.local.env"))
from agentebc.config import Settings, _legacy_sql_connection_string
from agentebc.sql_reader import SqlReadOnlyClient
Settings.load_fresh()
os.environ["SQL_SERVER"] = "192.168.10.190"
c = SqlReadOnlyClient(_legacy_sql_connection_string())

ASSETS = [
    "AF-00790", "AF-00794", "AF-00797", "AF-00798", "AF-00799", "AF-00800",
    "AF-00801", "AF-00802", "AF-00803", "AF-00804", "AF-00805", "AF-00806",
    "AF-00807", "AF-00808", "AF-00809", "AF-00810", "AF-00811", "AF-00812",
    "AF-00815", "AF-00816", "AF-00817", "AF-00824", "AF-00828", "AF-00829",
    "AF-00843", "AF-00844", "AF-00846", "AF-00848", "AF-00851",
]

gjl = "[dbo].[Malla Publicidad$Gen_ Journal Line$437dbf0e-84ff-417a-965d-ed2bb9650972]"
gjl_ext = "[dbo].[Malla Publicidad$Gen_ Journal Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]"
dd = "[dbo].[Malla Publicidad$Default Dimension$437dbf0e-84ff-417a-965d-ed2bb9650972]"
dse = "[dbo].[Malla Publicidad$Dimension Set Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]"


def norm_dim(val) -> str:
    if val is None:
        return ""
    v = str(val).strip()
    if v.replace(".", "", 1).isdigit():
        if "." in v:
            v = v.split(".", 1)[0]
        return v.zfill(4) if v.isdigit() else v
    return v


def dims_for_set(dset: int) -> dict[str, str]:
    if not dset:
        return {}
    rows = c.query(
        f"SELECT [Dimension Code] AS dim, [Dimension Value Code] AS val FROM {dse} WHERE [Dimension Set ID] = ?",
        (dset,),
        max_rows=30,
    )
    return {str(r["dim"]): norm_dim(str(r["val"])) for r in rows}


def lookup_dimension_set_id(principal: str, zona: str, soporte: str) -> int | None:
    if not (principal or zona or soporte):
        return None
    q = f"""
    SELECT TOP 1 d.[Dimension Set ID] AS dset
    FROM {dse} d
    WHERE d.[Dimension Set ID] IN (
        SELECT [Dimension Set ID] FROM {dse}
        WHERE [Dimension Code] = N'PRINCIPAL' AND [Dimension Value Code] = ?
    )
    AND d.[Dimension Set ID] IN (
        SELECT [Dimension Set ID] FROM {dse}
        WHERE [Dimension Code] = N'ZONA' AND [Dimension Value Code] = ?
    )
    AND d.[Dimension Set ID] IN (
        SELECT [Dimension Set ID] FROM {dse}
        WHERE [Dimension Code] = N'SOPORTE' AND [Dimension Value Code] = ?
    )
    GROUP BY d.[Dimension Set ID]
    ORDER BY COUNT(*) ASC, d.[Dimension Set ID] ASC
    """
    rows = c.query(q, (principal, zona, soporte), max_rows=5)
    return int(rows[0]["dset"]) if rows else None


fa_by: dict[str, dict[str, str]] = {}

ext_cols = c.query(
    """SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = N'Malla Publicidad$Gen_ Journal Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext'
    AND COLUMN_NAME LIKE N'Global Dimension%Code%'""",
    (),
    max_rows=20,
)
ext_dim_cols = {}
for r in ext_cols:
    cn = str(r["COLUMN_NAME"])
    for n in (3, 4, 5):
        if cn.startswith(f"Global Dimension {n} Code"):
            ext_dim_cols[n] = cn

ext_sel = ""
if ext_dim_cols.get(3):
    ext_sel = (
        f", ext.[{ext_dim_cols[3]}] AS gd3, ext.[{ext_dim_cols[4]}] AS gd4, "
        f"ext.[{ext_dim_cols[5]}] AS gd5"
    )

all_lines = c.query(
    f"""SELECT g.[Line No_], g.[Account No_] AS cuenta, g.[Amount], g.[Dimension Set ID] AS dset,
        g.[Budgeted FA No_] AS bfano, g.[Description], g.[FA Posting Type]
        {ext_sel}
    FROM {gjl} g
    LEFT JOIN {gjl_ext} ext ON ext.[Line No_] = g.[Line No_]
      AND ext.[Journal Template Name] = g.[Journal Template Name]
      AND ext.[Journal Batch Name] = g.[Journal Batch Name]
    WHERE g.[Journal Template Name] = N'ACTIVOS' AND g.[Journal Batch Name] = N'GENERICO'
      AND g.[Document No_] = N'AMORTNOV26'
    ORDER BY g.[Line No_]""",
    (),
    max_rows=2000,
)

by_line = {int(r["Line No_"]): r for r in all_lines}
print(f"Total líneas AMORTNOV26: {len(all_lines)}")
print("Muestra parejas (281 seguida de 68):")
for i, r in enumerate(all_lines[:6]):
    print(f"  L{r['Line No_']} {r['cuenta']} amt={float(r['Amount']):.2f} dset={r['dset']} bfano={r.get('bfano')}")

# index 281 lines for pairing: typically 68 line = 281 line + 1000
pairs_281: dict[int, dict] = {}
for r in all_lines:
    cuenta = str(r["cuenta"])
    if cuenta.startswith("281"):
        ln = int(r["Line No_"])
        pairs_281[ln + 1000] = r  # 68 suele ser +1000

lines_68 = [r for r in all_lines if str(r["cuenta"]).startswith("68")]
print(f"Líneas 68*: {len(lines_68)}")

# AF del diario (pares 281)
afs_in_journal: set[str] = set()
for r in all_lines:
    cu = str(r["cuenta"]).strip()
    if cu.startswith("AF-"):
        afs_in_journal.add(cu)
if afs_in_journal:
    ph = ",".join("?" * len(afs_in_journal))
    fa_dims_rows = c.query(
        f"SELECT [No_] AS fa, [Dimension Code] AS dim, [Dimension Value Code] AS val "
        f"FROM {dd} WHERE [Table ID] = 5600 AND [No_] IN ({ph})",
        tuple(sorted(afs_in_journal)),
        max_rows=10000,
    )
    for r in fa_dims_rows:
        fa_by.setdefault(str(r["fa"]).strip(), {})[str(r["dim"]).strip()] = norm_dim(str(r["val"]))
    print(f"AF distintos en diario: {len(afs_in_journal)} (dims cargadas: {len(fa_by)})")

# what dim codes in 9307
d9307 = dims_for_set(9307)
print("Contenido dimset 9307:", d9307)

ok = bad = no_af = 0
issues: list[str] = []
matched_af: set[str] = set()

for r in lines_68:
    line_no = int(r["Line No_"])
    cuenta = str(r["cuenta"])
    act = int(r["dset"] or 0)
    amt = float(r["Amount"] or 0)
    gd3 = norm_dim(r.get("gd3"))
    gd4 = norm_dim(r.get("gd4"))
    gd5 = norm_dim(r.get("gd5"))

    partner = pairs_281.get(line_no) or by_line.get(line_no - 1000)
    af = ""
    ref_dset = None
    if partner:
        cuenta_p = str(partner["cuenta"]).strip()
        if cuenta_p.startswith("AF-"):
            af = cuenta_p
        elif str(partner["cuenta"]).startswith("281"):
            af = str(partner.get("bfano") or "").strip()
        ref_dset = int(partner["dset"] or 0) if partner.get("dset") else None
        if not af:
            desc = str(partner.get("Description") or "")
            i = desc.find("AF-")
            if i >= 0:
                af = desc[i : i + 9]

    if not af or not af.startswith("AF-") or af not in fa_by:
        no_af += 1
        if act in (0, 9307):
            bad += 1
            issues.append(
                f"  L{line_no} {cuenta} {amt:.2f}: dset={act} — AF no identificado en pareja 281"
            )
        continue

    matched_af.add(af)
    d = fa_by.get(af, {})
    p, z, s = d.get("PRINCIPAL", ""), d.get("ZONA", ""), d.get("SOPORTE", "")
    target = lookup_dimension_set_id(p, z, s)
    if target is None:
        bad += 1
        issues.append(f"  L{line_no} {af}: sin dimset para P={p} Z={z} S={s}")
        continue

    ext_ok = (not gd3 or not p or gd3 == p) and (not gd4 or not z or gd4 == z) and (not gd5 or not s or gd5 == s)

    got = dims_for_set(act)
    trip_ok = (
        got.get("PRINCIPAL", "") == p
        and got.get("ZONA", "") == z
        and got.get("SOPORTE", "") == s
    )

    if trip_ok and ext_ok:
        ok += 1
        if act != target and af in ASSETS:
            issues.append(
                f"  ID distinto OK valores: L{line_no} {af} dset {act} vs ficha {target} "
                f"pero P/Z/S={p}/{z}/{s} correctos"
            )
        continue

    if act == target and ext_ok:
        ok += 1
    else:
        bad += 1
        got = dims_for_set(act)
        ref_note = ""
        if ref_dset and ref_dset == target:
            ref_note = " (línea 281 SÍ tiene dimset correcto)"
        elif ref_dset:
            ref_got = dims_for_set(ref_dset)
            ref_note = (
                f" (línea 281 dset={ref_dset} "
                f"{ref_got.get('PRINCIPAL')}/{ref_got.get('ZONA')}/{ref_got.get('SOPORTE')})"
            )
        issues.append(
            f"  MAL L{line_no} {af} {cuenta} {amt:.2f}: 68 dset={act} "
            f"({got.get('PRINCIPAL')}/{got.get('ZONA')}/{got.get('SOPORTE')}) "
            f"esperado {target} ({p}/{z}/{s}) ext={gd3 or '—'}/{gd4 or '—'}/{gd5 or '—'}"
            f"{ref_note}"
        )

missing_af = [a for a in ASSETS if a not in matched_af]
print(f"\n=== Resultado AMORTNOV26 (todos los AF) ===")
print(f"OK: {ok} | Incorrectas: {bad} | 68 sin AF en ficha: {no_af}")
print(f"Parejas con AF distintos: {len(matched_af)}")

missing_af = [a for a in ASSETS if a not in matched_af]
print(f"\nDe los 29 AF del proyecto en diario: {len(ASSETS) - len(missing_af)}/{len(ASSETS)}")
if missing_af:
    print("  No aparecen:", ", ".join(missing_af))
else:
    print("  Los 29 AF del proyecto están en el diario.")

dist = defaultdict(int)
for r in lines_68:
    if str(r.get("bfano") or "") in ASSETS or any(
        pairs_281.get(int(r["Line No_"]), {}).get("bfano") in ASSETS
        for _ in [0]
    ):
        pass
for r in lines_68:
    # only count for matched
    pass

n9307 = sum(1 for r in lines_68 if int(r["dset"] or 0) == 9307)
n0 = sum(1 for r in lines_68 if int(r["dset"] or 0) == 0)
n_correct_dset = sum(1 for r in lines_68 if int(r["dset"] or 0) >= 22618)

print(f"\nTodas las 68*: dset 9307={n9307}, dset 0={n0}, dset >=22618 (con P/Z/S)={n_correct_dset}")

proj_ok = proj_bad = 0
for r in lines_68:
    line_no = int(r["Line No_"])
    partner = pairs_281.get(line_no) or by_line.get(line_no - 1000)
    if not partner:
        continue
    af = str(partner["cuenta"]).strip()
    if af not in ASSETS:
        continue
    act = int(r["dset"] or 0)
    d = fa_by.get(af, {})
    p, z, s = d.get("PRINCIPAL", ""), d.get("ZONA", ""), d.get("SOPORTE", "")
    got = dims_for_set(act)
    if got.get("PRINCIPAL") == p and got.get("ZONA") == z and got.get("SOPORTE") == s:
        proj_ok += 1
    else:
        proj_bad += 1

print(f"\n=== 29 AF monitorizados (valores P/Z/S en línea 68) ===")
print(f"Correctos: {proj_ok} | Incorrectos o sin P/Z/S: {proj_bad}")

print(f"\nIncidencias detalle ({len(issues)}):")
for x in issues:
    if x.startswith("  ID distinto"):
        continue
    print(x)
id_only = [x for x in issues if x.startswith("  ID distinto")]
if id_only:
    print(f"\nSolo Dimension Set ID distinto (valores P/Z/S OK): {len(id_only)} líneas")