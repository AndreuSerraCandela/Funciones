# -*- coding: utf-8 -*-
"""Parking Grepsa teórico (varios, sin origen, sin contrato) → Excel."""
from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pyodbc
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import FormulaRule
from openpyxl.chart import BarChart, Reference

ENV_PATH = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
ZONAS = ("0058", "0061", "0136", "0137", "0138", "0139", "0140", "0144", "0145", "0150")
TIPO_JOB = {0: "Por Campaña", 1: "Por Temporada", 2: "Anual", 3: "Otros", 4: "Reserva", 5: "Propuesta"}
TIPO_DUR = {0: "Meses", 1: "Quincenas", 2: "Semanas", 3: "Catorcenas", 4: "Días", 5: "—"}
ESTADO_RES = {0: "Reservado", 1: "Reservado fijo", 2: "Ocupado", 3: "Ocupado fijo", 4: "Libre", 5: "Anulado"}
STATUS_JOB = {0: "Planificación", 1: "Presupuesto", 2: "Pedido", 3: "Terminado"}
MESES_ES = {1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun",
            7: "jul", 8: "ago", 9: "sep", 10: "oct", 11: "nov", 12: "dic"}
Q2 = Decimal("0.01")
DIAS_MES_TARIFA = Decimal("21")
APP = "7a7d3479-e693-4f3d-8336-aac424523182"
STD = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MP = "Malla Publicidad"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def q2(v: Decimal) -> Decimal:
    return v.quantize(Q2, rounding=ROUND_HALF_UP)


def as_dec(v) -> Decimal:
    if v is None:
        return Decimal("0")
    return Decimal(str(v))


def as_date(v) -> date | None:
    if v is None:
        return None
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    return None


def es_opcion_o_bloqueo(descr: str, tipo_job: int) -> bool:
    """Tipo Reserva, o convención de medios: 'r.' / 'r-' / 'reserva' en la descripción."""
    if int(tipo_job or 0) == 4:
        return True
    d = (descr or "").strip().lower()
    if d.startswith("r.") or d.startswith("r-"):
        return True
    if "reserva" in d:
        return True
    return False


def month_key(d: date) -> str:
    return f"{MESES_ES[d.month]}-{d.year % 100:02d}"


def month_span(d1: date, d2: date) -> list[str]:
    keys: list[str] = []
    y, m = d1.year, d1.month
    end_y, end_m = d2.year, d2.month
    while (y, m) <= (end_y, end_m):
        keys.append(f"{MESES_ES[m]}-{y % 100:02d}")
        if m == 12:
            y, m = y + 1, 1
        else:
            m += 1
    return keys


def split_months(tarifa_mensual: Decimal, ini: date, fin: date) -> tuple[Decimal, dict[str, Decimal], int, Decimal]:
    """Tarifa OPI SMAP es €/mes. Precio día = mensual / 21. Importe = precio día × días."""
    if not ini or not fin or fin < ini or tarifa_mensual <= 0:
        return Decimal("0"), {}, 0, Decimal("0")
    dias = (fin - ini).days + 1
    daily = tarifa_mensual / DIAS_MES_TARIFA
    bruto = daily * Decimal(dias)
    by_m: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    d = ini
    while d <= fin:
        by_m[month_key(d)] += daily
        d += timedelta(days=1)
    rounded = {k: q2(v) for k, v in by_m.items()}
    total = q2(bruto)
    drift = total - sum(rounded.values(), Decimal("0"))
    if drift and rounded:
        last = list(rounded.keys())[-1]
        rounded[last] = q2(rounded[last] + drift)
    return total, rounded, dias, q2(daily)


def split_from_daily(daily: Decimal, ini: date, fin: date) -> tuple[Decimal, dict[str, Decimal], int]:
    if not ini or not fin or fin < ini:
        return Decimal("0"), {}, 0
    dias = (fin - ini).days + 1
    if daily <= 0:
        return Decimal("0"), {}, dias
    bruto = daily * Decimal(dias)
    by_m: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    d = ini
    while d <= fin:
        by_m[month_key(d)] += daily
        d += timedelta(days=1)
    rounded = {k: q2(v) for k, v in by_m.items()}
    total = q2(bruto)
    drift = total - sum(rounded.values(), Decimal("0"))
    if drift and rounded:
        last = list(rounded.keys())[-1]
        rounded[last] = q2(rounded[last] + drift)
    return total, rounded, dias


def connect(env: dict[str, str]):
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
        f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};"
        "TrustServerCertificate=yes;",
        timeout=30,
    )


def prefix_year(year: int) -> str:
    return f"PR{year % 100:02d}-"


def fetch_no_facturadas(cur, year: int) -> list[dict]:
    """Contratos Grepsa con ALQ.OPI de Malla: SMAP no lo factura Grepsa; se reparte el PVP del circuito."""
    pref = prefix_year(year)
    zonas_in = ",".join(f"N'{z}'" for z in ZONAS)
    nproy = "N" + chr(0x00BA) + " Proyecto"
    nres = "N" + chr(0x00BA) + " Recurso"
    nlin = "N" + chr(0x00BA) + " linea proyecto"
    nresa = "N" + chr(0x00BA) + " Reserva"
    cur.execute(f"""
SELECT DISTINCT j.[No_] AS Proyecto
FROM dbo.[Grepsa$Job${STD}] j
INNER JOIN dbo.[Grepsa$Job Planning Line${STD}] p ON p.[Job No_] = j.[No_]
INNER JOIN dbo.[Grepsa$Resource${STD}$ext] re ON re.[No_] = p.[No_]
WHERE j.[No_] LIKE N'{pref}%'
  AND j.[Starting Date] >= '{year}-01-01' AND j.[Starting Date] < '{year + 1}-01-01'
  AND p.[Type] = 0
  AND RTRIM(re.[Global Dimension 4 Code${APP}]) IN ({zonas_in})
  AND EXISTS (
    SELECT 1
    FROM dbo.[Grepsa$Job Planning Line${STD}] p2
    INNER JOIN dbo.[Grepsa$Resource${STD}$ext] re2 ON re2.[No_] = p2.[No_]
    WHERE p2.[Job No_] = j.[No_] AND p2.[Type] = 0
      AND re2.[Recurso Agrupado${APP}] = 1
      AND (re2.[Empresa Origen${APP}] LIKE N'Malla%' OR re2.[Tipo Recurso${APP}] = N'ALQOPI')
  )
""")
    jobs = [(r[0] or "").strip() for r in cur.fetchall()]
    out: list[dict] = []
    for job in jobs:
        cur.execute(f"""
SELECT j.[Description], j.[Bill-to Customer No_], c.[Name],
       j.[Starting Date], j.[Ending Date],
       p.[No_] AS Agrupado, p.[Description] AS DescrAgrup,
       p.[Unit Price] AS PVP, p.[Line Amount] AS Imp,
       pe.[Precio Tarifa${APP}] AS Tarifa
FROM dbo.[Grepsa$Job${STD}] j
INNER JOIN dbo.[Grepsa$Job Planning Line${STD}] p ON p.[Job No_] = j.[No_]
INNER JOIN dbo.[Grepsa$Job Planning Line${STD}$ext] pe
  ON pe.[Job No_] = p.[Job No_] AND pe.[Job Task No_] = p.[Job Task No_] AND pe.[Line No_] = p.[Line No_]
INNER JOIN dbo.[Grepsa$Resource${STD}$ext] re ON re.[No_] = p.[No_]
LEFT JOIN dbo.[Grepsa$Customer${STD}] c ON c.[No_] = j.[Bill-to Customer No_]
WHERE j.[No_] = ?
  AND p.[Type] = 0 AND re.[Recurso Agrupado${APP}] = 1
  AND (re.[Empresa Origen${APP}] LIKE N'Malla%' OR re.[Tipo Recurso${APP}] = N'ALQOPI')
""", job)
        cab = cur.fetchone()
        if not cab:
            continue
        descr, cliente, nom_cli, ini_p, fin_p, rec_agrup, descr_agrup, pvp_g, imp_g, tar_g = cab

        cur.execute(f"""
SELECT TOP 1 j.[No_], p.[Line Amount], p.[Unit Price], pe.[Precio Tarifa${APP}], p.[No_]
FROM dbo.[{MP}$Job${STD}] j
INNER JOIN dbo.[{MP}$Job${STD}$ext] je ON je.[No_] = j.[No_]
INNER JOIN dbo.[{MP}$Job Planning Line${STD}] p ON p.[Job No_] = j.[No_]
INNER JOIN dbo.[{MP}$Job Planning Line${STD}$ext] pe
  ON pe.[Job No_] = p.[Job No_] AND pe.[Job Task No_] = p.[Job Task No_] AND pe.[Line No_] = p.[Line No_]
INNER JOIN dbo.[{MP}$Resource${STD}$ext] re ON re.[No_] = p.[No_]
WHERE RTRIM(je.[Proyecto en empresa Origen${APP}]) = ?
  AND p.[Type] = 0 AND re.[Recurso Agrupado${APP}] = 1
ORDER BY p.[Line No_]
""", job)
        malla = cur.fetchone()
        if malla:
            proy_malla, venta, pvp_m, tar_m, rec_malla = malla
            venta = as_dec(venta) or as_dec(tar_m) or as_dec(pvp_m)
            rec_agrup_malla = (rec_malla or "ALQ.OPI").strip()
        else:
            proy_malla, rec_agrup_malla = "", (rec_agrup or "").strip()
            venta = as_dec(imp_g) or as_dec(tar_g) or as_dec(pvp_g)

        dias_malla = 0
        n_res_malla = 0
        if proy_malla:
            cur.execute(f"""
SELECT r.[Fecha inicio], r.[Fecha fin]
FROM dbo.[{MP}$Reserva${APP}] r
WHERE r.[{nproy}] = ? AND r.[Estado] <> 5
  AND (r.[Recurso Agrupado] = ? OR r.[Recurso Agrupado] = N'ALQ.OPI')
""", proy_malla, rec_agrup_malla)
            for ini_r, fin_r in cur.fetchall():
                a, b = as_date(ini_r), as_date(fin_r)
                if a and b and b >= a:
                    dias_malla += (b - a).days + 1
                    n_res_malla += 1

        cur.execute(f"""
SELECT p.[Line No_], p.[No_], r.[Name], p.[Description],
       p.[Planning Date], pe.[Fecha Final${APP}],
       RTRIM(re.[Global Dimension 4 Code${APP}]) AS Zona, zv.[Name] AS NombreZona
FROM dbo.[Grepsa$Job Planning Line${STD}] p
INNER JOIN dbo.[Grepsa$Job Planning Line${STD}$ext] pe
  ON pe.[Job No_] = p.[Job No_] AND pe.[Job Task No_] = p.[Job Task No_] AND pe.[Line No_] = p.[Line No_]
INNER JOIN dbo.[Grepsa$Resource${STD}] r ON r.[No_] = p.[No_]
INNER JOIN dbo.[Grepsa$Resource${STD}$ext] re ON re.[No_] = p.[No_]
LEFT JOIN dbo.[Grepsa$Dimension Value${STD}] zv
  ON zv.[Dimension Code] = N'ZONA' AND zv.[Code] = RTRIM(re.[Global Dimension 4 Code${APP}])
WHERE p.[Job No_] = ? AND p.[Type] = 0
  AND RTRIM(re.[Global Dimension 4 Code${APP}]) IN ({zonas_in})
ORDER BY p.[Line No_]
""", job)
        smap_lines = cur.fetchall()

        dias_grepsa = 0
        det = []
        for linea, recurso, nom, descr_lin, ini_l, fin_l, zona, nom_zona in smap_lines:
            cur.execute(f"""
SELECT r.[Fecha inicio], r.[Fecha fin], r.[{nresa}]
FROM dbo.[Grepsa$Reserva${APP}] r
WHERE r.[{nproy}] = ? AND r.[{nres}] = ? AND r.[Estado] <> 5
  AND (r.[{nlin}] = ? OR r.[{nlin}] = 0)
""", job, recurso, int(linea or 0))
            resv = cur.fetchall()
            if resv:
                inis = [as_date(x[0]) for x in resv if as_date(x[0])]
                fins = [as_date(x[1]) for x in resv if as_date(x[1])]
                ini, fin = min(inis), max(fins)
                nres_txt = ", ".join(str(x[2]) for x in resv[:8])
            else:
                ini, fin = as_date(ini_l), as_date(fin_l)
                nres_txt = ""
            dias = (fin - ini).days + 1 if ini and fin and fin >= ini else 0
            dias_grepsa += dias
            det.append({
                "linea": int(linea or 0), "recurso": (recurso or "").strip(),
                "nombre": (nom or "").strip(), "descr": (descr_lin or "").strip(),
                "ini": ini, "fin": fin, "dias": dias, "zona": (zona or "").strip(),
                "nom_zona": (nom_zona or "").strip(), "nres": nres_txt,
            })

        total_dias = dias_malla + dias_grepsa
        daily = (venta / Decimal(total_dias)) if total_dias else Decimal("0")
        for d in det:
            importe, meses, dias = split_from_daily(daily, d["ini"], d["fin"])
            out.append({
                "Empresa": "Grepsa",
                "Proyecto": job,
                "Proyecto Malla": proy_malla,
                "Descripción proyecto": (descr or "").strip(),
                "Cliente": (cliente or "").strip(),
                "Nombre cliente": (nom_cli or "").strip(),
                "Recurso agrupado": (rec_agrup or rec_agrup_malla or "").strip(),
                "Descr. agrupado": (descr_agrup or "").strip(),
                "Venta circuito": q2(venta),
                "Días OPI Malla": dias_malla,
                "Reservas OPI Malla": n_res_malla,
                "Días SMAP Grepsa": dias_grepsa,
                "Días circuito": total_dias,
                "Nº línea": d["linea"],
                "Recurso": d["recurso"],
                "Nombre recurso": d["nombre"],
                "Zona": d["zona"],
                "Nombre zona": d["nom_zona"],
                "Inicio línea": d["ini"],
                "Fin línea": d["fin"],
                "Días": dias,
                "Nº reserva": d["nres"],
                "Precio tarifa teórica": q2(daily),
                "Importe teórico": importe,
                "Descripción línea": d["descr"],
                "_meses": meses,
            })
    return out


def style_header(ws, row: int, fill_hex: str):
    fill = PatternFill("solid", fgColor=fill_hex)
    font = Font(bold=True, color="FFFFFF", name="Calibri", size=10)
    thin = Border(
        left=Side(style="thin", color="B0B0B0"),
        right=Side(style="thin", color="B0B0B0"),
        top=Side(style="thin", color="B0B0B0"),
        bottom=Side(style="thin", color="B0B0B0"),
    )
    for cell in ws[row]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = thin


def apply_body(ws, start: int, end: int, money_cols: set[int], date_cols: set[int], int_cols: set[int]):
    thin = Border(
        left=Side(style="thin", color="D0D0D0"),
        right=Side(style="thin", color="D0D0D0"),
        top=Side(style="thin", color="D0D0D0"),
        bottom=Side(style="thin", color="D0D0D0"),
    )
    fill_alt = PatternFill("solid", fgColor="F7F9FC")
    for r in range(start, end + 1):
        for c in ws[r]:
            c.font = Font(name="Calibri", size=10)
            c.border = thin
            c.alignment = Alignment(vertical="center")
            if r % 2 == 0:
                if not c.fill or c.fill.fgColor is None or c.fill.fgColor.rgb in ("00000000", "0"):
                    c.fill = fill_alt
        for col in money_cols:
            ws.cell(r, col).number_format = '#,##0.00'
        for col in date_cols:
            ws.cell(r, col).number_format = "DD/MM/YYYY"
        for col in int_cols:
            ws.cell(r, col).number_format = "0"


def autosize(ws, max_width=42):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        length = 0
        for cell in col[:80]:
            v = cell.value
            if v is None:
                continue
            length = max(length, min(len(str(v)), max_width))
        ws.column_dimensions[letter].width = max(10, min(length + 2, max_width))


def main(year: int):
    pref = prefix_year(year)
    out_path = Path.home() / "Desktop" / f"Parking_Grepsa_teorico_varios_{year}.xlsx"
    env = load_env(ENV_PATH)
    cn = connect(env)
    cur = cn.cursor()

    sql_lineas = f"""
SELECT
  j.[No_] AS Proyecto,
  j.[Description] AS DescrProyecto,
  j.[Bill-to Customer No_] AS Cliente,
  c.[Name] AS NombreCliente,
  j.[Status] AS StatusJob,
  je.[Tipo${APP}] AS TipoJob,
  j.[Starting Date] AS IniProyecto,
  j.[Ending Date] AS FinProyecto,
  p.[Job Task No_] AS Tarea,
  p.[Line No_] AS Linea,
  p.[No_] AS Recurso,
  r.[Name] AS NombreRecurso,
  RTRIM(re.[Global Dimension 4 Code${APP}]) AS ZonaRecurso,
  RTRIM(pe.[Shortcut Dimension 4 Code${APP}]) AS ZonaLinea,
  p.[Planning Date] AS IniLinea,
  pe.[Fecha Final${APP}] AS FinLinea,
  pe.[Duracion${APP}] AS Duracion,
  pe.[Tipo Duracion${APP}] AS TipoDuracion,
  p.[Quantity] AS Cantidad,
  ISNULL(pe.[Cdad_ Soportes${APP}], 0) AS CdadSoportes,
  p.[Unit Price] AS PVP,
  p.[Line Amount] AS ImpLineaBC,
  pe.[Precio Tarifa${APP}] AS PrecioTarifa,
  re.[Alquiler Anual${APP}] AS AlquilerAnual,
  p.[Description] AS DescrLinea,
  zv.[Name] AS NombreZona
FROM dbo.[Grepsa$Job${STD}] j
INNER JOIN dbo.[Grepsa$Job${STD}$ext] je ON je.[No_] = j.[No_]
INNER JOIN dbo.[Grepsa$Job Planning Line${STD}] p ON p.[Job No_] = j.[No_]
INNER JOIN dbo.[Grepsa$Job Planning Line${STD}$ext] pe
  ON pe.[Job No_] = p.[Job No_] AND pe.[Job Task No_] = p.[Job Task No_] AND pe.[Line No_] = p.[Line No_]
INNER JOIN dbo.[Grepsa$Resource${STD}] r ON r.[No_] = p.[No_]
INNER JOIN dbo.[Grepsa$Resource${STD}$ext] re ON re.[No_] = p.[No_]
LEFT JOIN dbo.[Grepsa$Customer${STD}] c ON c.[No_] = j.[Bill-to Customer No_]
LEFT JOIN dbo.[Grepsa$Dimension Value${STD}] zv
  ON zv.[Dimension Code] = N'ZONA' AND zv.[Code] = RTRIM(re.[Global Dimension 4 Code${APP}])
WHERE j.[No_] LIKE N'{pref}%'
  AND j.[Starting Date] >= '{year}-01-01' AND j.[Starting Date] < '{year + 1}-01-01'
  AND p.[Type] = 0 AND p.[No_] <> N''
  AND RTRIM(re.[Global Dimension 4 Code${APP}]) IN ({",".join("N'"+z+"'" for z in ZONAS)})
  AND RTRIM(ISNULL(je.[Proyecto en empresa Origen${APP}], N'')) = N''
  AND ISNULL(je.[Tipo${APP}], 0) <> 4
  AND NOT EXISTS (
    SELECT 1
    FROM dbo.[Grepsa$Sales Header${STD}] sh
    INNER JOIN dbo.[Grepsa$Sales Header${STD}$ext] she
      ON she.[Document Type] = sh.[Document Type] AND she.[No_] = sh.[No_]
    WHERE sh.[Document Type] = 1
      AND she.[Nº Proyecto${APP}] = j.[No_]
  )
ORDER BY j.[No_], p.[Line No_]
"""
    # The º in the identifier may fail if the Python file encoding doesn't match.
    # Build the column with NCHAR instead via a wrapper.
    nproy_col = "N" + chr(0x00BA) + f" Proyecto${APP}"
    sql_lineas = sql_lineas.replace(f"she.[Nº Proyecto${APP}]", f"she.[{nproy_col}]")

    cur.execute(sql_lineas)
    cols = [d[0] for d in cur.description]
    lineas = [dict(zip(cols, row)) for row in cur.fetchall()]

    nproy_r = "N" + chr(0x00BA) + " Proyecto"
    nres_r = "N" + chr(0x00BA) + " Recurso"
    nlin_r = "N" + chr(0x00BA) + " linea proyecto"
    nresa_r = "N" + chr(0x00BA) + " Reserva"
    sql_res = f"""
SELECT
  r.[{nproy_r}] AS Proyecto,
  r.[{nres_r}] AS Recurso,
  r.[{nlin_r}] AS Linea,
  r.[{nresa_r}] AS NReserva,
  r.[Fecha inicio] AS IniReserva,
  r.[Fecha fin] AS FinReserva,
  r.[Estado] AS Estado
FROM dbo.[Grepsa$Reserva${APP}] r
WHERE r.[{nproy_r}] LIKE N'{pref}%'
"""
    cur.execute(sql_res)
    reservas = [dict(zip([d[0] for d in cur.description], row)) for row in cur.fetchall()]
    nf_rows = fetch_no_facturadas(cur, year)
    cn.close()

    res_by = defaultdict(list)
    for rv in reservas:
        res_by[(rv["Proyecto"] or "").strip(), (rv["Recurso"] or "").strip()].append(rv)

    rows = []
    all_months: set[str] = set()
    min_d, max_d = None, None
    for ln in lineas:
        descr_proy = (ln["DescrProyecto"] or "").strip()
        if es_opcion_o_bloqueo(descr_proy, int(ln.get("TipoJob") or 0)):
            continue
        matches = res_by.get(((ln["Proyecto"] or "").strip(), (ln["Recurso"] or "").strip()), [])
        linea_no = int(ln["Linea"] or 0)
        exact = [x for x in matches if int(x["Linea"] or 0) in (0, linea_no)]
        use = [
            x for x in (exact or matches)
            if int(x["Estado"] or 0) != 5
        ]
        if not use:
            continue
        ini = as_date(ln["IniLinea"])
        fin = as_date(ln["FinLinea"])
        pt = as_dec(ln["PrecioTarifa"])
        alq = as_dec(ln["AlquilerAnual"])
        if pt > 0:
            tarifa, origen = pt, "Precio tarifa línea (€/mes)"
        else:
            tarifa, origen = alq, "Alquiler recurso (€/mes, campo Alquiler anual)"
        importe, meses, dias, precio_dia = split_months(tarifa, ini, fin)
        all_months.update(meses.keys())
        if ini:
            min_d = ini if min_d is None else min(min_d, ini)
        if fin:
            max_d = fin if max_d is None else max(max_d, fin)
        nres = ", ".join(str(x["NReserva"]) for x in use[:8]) if use else ""
        est = ", ".join(sorted({ESTADO_RES.get(int(x["Estado"] or 0), str(x["Estado"])) for x in use})) if use else ""
        ini_r = min((as_date(x["IniReserva"]) for x in use if as_date(x["IniReserva"])), default=None)
        fin_r = max((as_date(x["FinReserva"]) for x in use if as_date(x["FinReserva"])), default=None)
        rows.append({
            "Empresa": "Grepsa",
            "Proyecto": (ln["Proyecto"] or "").strip(),
            "Descripción proyecto": (ln["DescrProyecto"] or "").strip(),
            "Cliente": (ln["Cliente"] or "").strip(),
            "Nombre cliente": (ln["NombreCliente"] or "").strip(),
            "Estado proyecto": STATUS_JOB.get(int(ln["StatusJob"] or 0), str(ln["StatusJob"])),
            "Inicio proyecto": as_date(ln["IniProyecto"]),
            "Fin proyecto": as_date(ln["FinProyecto"]),
            "Tarea": (ln["Tarea"] or "").strip(),
            "Nº línea": linea_no,
            "Recurso": (ln["Recurso"] or "").strip(),
            "Nombre recurso": (ln["NombreRecurso"] or "").strip(),
            "Zona": (ln["ZonaRecurso"] or "").strip(),
            "Nombre zona": (ln["NombreZona"] or "").strip(),
            "Zona línea": (ln["ZonaLinea"] or "").strip(),
            "Inicio línea": ini,
            "Fin línea": fin,
            "Días": dias,
            "Duración": as_dec(ln["Duracion"]),
            "Tipo duración": TIPO_DUR.get(int(ln["TipoDuracion"] or 5), str(ln["TipoDuracion"])),
            "Cdad. soportes": as_dec(ln["CdadSoportes"]),
            "Cantidad BC": as_dec(ln["Cantidad"]),
            "Precio tarifa teórica": precio_dia,
            "Importe teórico": importe,
            "Nº reserva": nres,
            "Inicio reserva": ini_r,
            "Fin reserva": fin_r,
            "Estado reserva": est,
            "Descripción línea": (ln["DescrLinea"] or "").strip(),
            "_meses": meses,
        })

    for r in nf_rows:
        if r.get("Inicio línea"):
            min_d = r["Inicio línea"] if min_d is None else min(min_d, r["Inicio línea"])
        if r.get("Fin línea"):
            max_d = r["Fin línea"] if max_d is None else max(max_d, r["Fin línea"])
    month_cols = month_span(min_d, max_d) if min_d and max_d else []

    wb = Workbook()

    # --- Criterio ---
    ws0 = wb.active
    ws0.title = "Criterio"
    ws0["A1"] = "Ventas teóricas parking Grepsa — proyectos sin contrato"
    ws0["A1"].font = Font(name="Calibri", size=16, bold=True, color="1F4E79")
    ws0.merge_cells("A1:F1")
    notas = [
        ("Empresa", "Grepsa"),
        ("Tipo documento", f"Proyectos {pref.rstrip('-')} con fecha inicio en {year}"),
        ("Recursos", "Parking SMAP: ZONA " + ", ".join(ZONAS) + " (0058 = Bisbe Berenguer; 0139/0150 sin recursos)"),
        ("Excluye", "Proyecto en empresa Origen informado (p. ej. PR26-G0246 → PR26-M0556 en 2026)"),
        ("Excluye", "Convertidos a contrato (existe pedido de venta con Nº Proyecto)"),
        ("Excluye", "Líneas de proyecto sin reserva (o solo reserva anulada)"),
        ("Excluye", "Tipo = Reserva (campo Job). Medios a menudo no lo rellenan."),
        ("Excluye", "Descripción con 'reserva' o que empieza por 'r.' / 'r-' (bloqueo/opción, no venta)"),
        ("No filtra", "Ni cliente ni estado del proyecto. Basta con que no haya contrato."),
        ("Precio tarifa teórica", "€/día = (precio tarifa línea o alquiler del recurso) / 21. Ej. 450 €/mes → 21,43 €/día"),
        ("Importe teórico", "Precio tarifa teórica × días de la línea (inclusive)"),
        ("Reparto mensual", "Mismo precio día en cada día calendario del periodo de la línea"),
        ("No facturadas", "Contrato Grepsa con recurso agrupado de Malla (ALQ.OPI). Malla factura el circuito, incluidas las OPI SMAP de Grepsa."),
        ("Cálculo no facturadas", "PVP circuito Malla × días reserva SMAP / (días reserva OPI Malla + días SMAP Grepsa). Ejemplo PR26-G0280 → PR26-M0626."),
        ("Generado", datetime.now().strftime("%d/%m/%Y %H:%M")),
        ("Líneas", str(len(rows))),
        ("Proyectos", str(len({r["Proyecto"] for r in rows}))),
        ("Importe total teórico", str(sum((r["Importe teórico"] for r in rows), Decimal("0")))),
        ("Líneas no facturadas", str(len(nf_rows))),
        ("Proyectos no facturados", str(len({r["Proyecto"] for r in nf_rows}))),
        ("Importe no facturado", str(sum((r["Importe teórico"] for r in nf_rows), Decimal("0")))),
    ]
    ws0["A3"] = "Campo"
    ws0["B3"] = "Valor"
    style_header(ws0, 3, "1F4E79")
    for i, (k, v) in enumerate(notas, start=4):
        ws0.cell(i, 1, k)
        ws0.cell(i, 2, v)
        ws0.cell(i, 1).font = Font(name="Calibri", size=10, bold=True)
        ws0.cell(i, 2).font = Font(name="Calibri", size=10)
        ws0.cell(i, 2).alignment = Alignment(wrap_text=True)
    ws0.column_dimensions["A"].width = 22
    ws0.column_dimensions["B"].width = 110
    ws0.row_dimensions[1].height = 24
    ws0.freeze_panes = "A4"
    ws0.print_title_rows = "1:3"
    ws0.page_setup.orientation = "landscape"
    ws0.page_setup.fitToPage = True
    ws0.page_setup.fitToWidth = 1
    ws0.page_setup.fitToHeight = 1
    ws0.page_setup.paperSize = ws0.PAPERSIZE_A4
    ws0.oddHeader.left.text = "Parking Grepsa teórico"
    ws0.oddFooter.right.text = "Pág. &P / &N"

    # --- Lineas ---
    ws1 = wb.create_sheet("Líneas", 0)
    base_headers = [
        "Empresa", "Proyecto", "Descripción proyecto", "Cliente", "Nombre cliente",
        "Estado proyecto", "Inicio proyecto", "Fin proyecto", "Tarea", "Nº línea",
        "Recurso", "Nombre recurso", "Zona", "Nombre zona", "Zona línea",
        "Inicio línea", "Fin línea", "Días", "Duración", "Tipo duración",
        "Cdad. soportes", "Cantidad BC", "Precio tarifa teórica", "Importe teórico",
        "Nº reserva", "Inicio reserva", "Fin reserva", "Estado reserva",
        "Descripción línea",
    ]
    headers = base_headers + month_cols
    ws1.append(headers)
    style_header(ws1, 1, "1F4E79")
    ws1.row_dimensions[1].height = 32
    ws1.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows)+1}"
    ws1.freeze_panes = "C2"
    ws1.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(2, len(rows)+1)}"

    money_names = {
        "Precio tarifa teórica", "Importe teórico",
    } | set(month_cols)
    date_names = {"Inicio proyecto", "Fin proyecto", "Inicio línea", "Fin línea", "Inicio reserva", "Fin reserva"}
    int_names = {"Nº línea", "Días"}
    idx = {h: i + 1 for i, h in enumerate(headers)}
    money_cols_i = {idx[h] for h in money_names if h in idx}
    date_cols_i = {idx[h] for h in date_names if h in idx}
    int_cols_i = {idx[h] for h in int_names if h in idx}

    fill_imp = PatternFill("solid", fgColor="FFF2CC")
    fill_mes = PatternFill("solid", fgColor="E2EFDA")

    for i, r in enumerate(rows, start=2):
        values = [r[h] if h in r else r["_meses"].get(h, None) for h in base_headers]
        for m in month_cols:
            values.append(r["_meses"].get(m) or None)
        for c, v in enumerate(values, start=1):
            cell = ws1.cell(i, c, float(v) if isinstance(v, Decimal) else v)
        ws1.cell(i, idx["Importe teórico"]).fill = fill_imp
        for m in month_cols:
            if r["_meses"].get(m):
                ws1.cell(i, idx[m]).fill = fill_mes

    last_data = 1 + len(rows)
    tot_row = last_data + 1
    ws1.cell(tot_row, 1, "TOTAL")
    ws1.cell(tot_row, 1).font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, len(headers) + 1):
        ws1.cell(tot_row, c).fill = PatternFill("solid", fgColor="1F4E79")
        ws1.cell(tot_row, c).font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for name in ("Días", "Importe teórico", *month_cols):
        col = idx[name]
        letter = get_column_letter(col)
        ws1.cell(tot_row, col, f"=SUM({letter}2:{letter}{last_data})")
        ws1.cell(tot_row, col).number_format = '#,##0.00' if name != "Días" else "0"

    apply_body(ws1, 2, last_data, money_cols_i, date_cols_i, int_cols_i)
    autosize(ws1)
    ws1.column_dimensions["C"].width = 38
    ws1.column_dimensions["L"].width = 36
    ws1.sheet_properties.pageSetUpPr.fitToPage = True
    ws1.page_setup.orientation = "landscape"
    ws1.page_setup.paperSize = ws1.PAPERSIZE_A3
    ws1.page_setup.fitToWidth = 1
    ws1.page_setup.fitToHeight = 0
    ws1.page_setup.horizontalCentered = True
    ws1.print_title_rows = "1:1"
    ws1.page_setup.scale = 70
    ws1.oddHeader.left.text = "&BLíneas parking teórico Grepsa"
    ws1.oddHeader.right.text = "&D"
    ws1.oddFooter.left.text = "Sin proyecto origen · sin contrato · con reserva"
    ws1.oddFooter.right.text = "Pág. &P / &N"
    ws1.page_setup.leftMargin = 0.4
    ws1.page_setup.rightMargin = 0.4
    ws1.page_setup.topMargin = 0.7
    ws1.page_setup.bottomMargin = 0.6
    ws1.sheet_view.showGridLines = False

    # --- Resumen ---
    ws2 = wb.create_sheet("Resumen", 1)
    res_headers = ["Proyecto", "Fecha inicio", "Fecha fin", "Descripción", "Líneas", "Días", "Importe teórico", *month_cols]
    ws2.append(res_headers)
    style_header(ws2, 1, "375623")
    ws2.row_dimensions[1].height = 32

    by_job: dict[str, dict] = {}
    for r in rows:
        j = r["Proyecto"]
        if j not in by_job:
            by_job[j] = {
                "Proyecto": j,
                "Fecha inicio": r["Inicio línea"],
                "Fecha fin": r["Fin línea"],
                "Descripción": r["Descripción proyecto"],
                "Líneas": 0,
                "Días": 0,
                "Importe teórico": Decimal("0"),
                "_meses": defaultdict(lambda: Decimal("0")),
            }
        rec = by_job[j]
        rec["Líneas"] += 1
        rec["Días"] += r["Días"]
        rec["Importe teórico"] += r["Importe teórico"]
        if r["Inicio línea"] and (rec["Fecha inicio"] is None or r["Inicio línea"] < rec["Fecha inicio"]):
            rec["Fecha inicio"] = r["Inicio línea"]
        if r["Fin línea"] and (rec["Fecha fin"] is None or r["Fin línea"] > rec["Fecha fin"]):
            rec["Fecha fin"] = r["Fin línea"]
        for m, v in r["_meses"].items():
            rec["_meses"][m] += v

    idx2 = {h: i + 1 for i, h in enumerate(res_headers)}
    money2 = {idx2[h] for h in (["Importe teórico"] + month_cols)}
    date2 = {idx2["Fecha inicio"], idx2["Fecha fin"]}
    int2 = {idx2["Líneas"], idx2["Días"]}

    for i, j in enumerate(sorted(by_job), start=2):
        rec = by_job[j]
        ws2.cell(i, 1, rec["Proyecto"])
        ws2.cell(i, 2, rec["Fecha inicio"])
        ws2.cell(i, 3, rec["Fecha fin"])
        ws2.cell(i, 4, rec["Descripción"])
        ws2.cell(i, 5, rec["Líneas"])
        ws2.cell(i, 6, rec["Días"])
        ws2.cell(i, 7, float(rec["Importe teórico"]))
        ws2.cell(i, 7).fill = fill_imp
        for m in month_cols:
            v = rec["_meses"].get(m)
            cell = ws2.cell(i, idx2[m], float(v) if v else None)
            if v:
                cell.fill = fill_mes

    last2 = 1 + len(by_job)
    tot2 = last2 + 1
    ws2.cell(tot2, 1, "TOTAL")
    for c in range(1, len(res_headers) + 1):
        ws2.cell(tot2, c).fill = PatternFill("solid", fgColor="375623")
        ws2.cell(tot2, c).font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for name in ("Líneas", "Días", "Importe teórico", *month_cols):
        col = idx2[name]
        letter = get_column_letter(col)
        ws2.cell(tot2, col, f"=SUM({letter}2:{letter}{last2})")
        ws2.cell(tot2, col).number_format = '#,##0.00' if name not in ("Líneas", "Días") else "0"

    apply_body(ws2, 2, last2, money2, date2, int2)
    ws2.auto_filter.ref = f"A1:{get_column_letter(len(res_headers))}{max(2, last2)}"
    ws2.freeze_panes = "E2"
    autosize(ws2)
    ws2.column_dimensions["D"].width = 42
    ws2.sheet_view.showGridLines = False
    ws2.page_setup.orientation = "landscape"
    ws2.page_setup.paperSize = ws2.PAPERSIZE_A3
    ws2.page_setup.fitToPage = True
    ws2.page_setup.fitToWidth = 1
    ws2.page_setup.fitToHeight = 1
    ws2.page_setup.horizontalCentered = True
    ws2.print_title_rows = "1:1"
    ws2.oddHeader.left.text = "&BResumen mensual parking teórico"
    ws2.oddFooter.left.text = "Importe = precio tarifa teórica × días"
    ws2.oddFooter.right.text = "Pág. &P / &N"
    ws2.page_setup.leftMargin = 0.5
    ws2.page_setup.rightMargin = 0.5
    ws2.page_setup.topMargin = 0.7
    ws2.page_setup.bottomMargin = 0.6

    # Mini chart of monthly totals
    if month_cols:
        chart_row = tot2 + 3
        ws2.cell(chart_row, 1, "Totales por mes")
        ws2.cell(chart_row, 1).font = Font(name="Calibri", size=12, bold=True, color="375623")
        ws2.cell(chart_row + 1, 1, "Mes")
        ws2.cell(chart_row + 1, 2, "Importe")
        style_header(ws2, chart_row + 1, "548235")
        for i, m in enumerate(month_cols):
            ws2.cell(chart_row + 2 + i, 1, m)
            letter = get_column_letter(idx2[m])
            ws2.cell(chart_row + 2 + i, 2, f"={letter}{tot2}")
            ws2.cell(chart_row + 2 + i, 2).number_format = '#,##0.00'
        chart = BarChart()
        chart.type = "col"
        chart.title = "Importe teórico por mes"
        chart.y_axis.title = "€"
        chart.style = 10
        data = Reference(ws2, min_col=2, min_row=chart_row + 1, max_row=chart_row + 1 + len(month_cols))
        cats = Reference(ws2, min_col=1, min_row=chart_row + 2, max_row=chart_row + 1 + len(month_cols))
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.shape = 4
        chart.width = 22
        chart.height = 8
        ws2.add_chart(chart, "D" + str(chart_row))

    def emit_pair(name_d, name_s, data, color, color2, footer):
        ws_d = wb.create_sheet(name_d)
        base = [
            "Empresa", "Proyecto", "Proyecto Malla", "Descripción proyecto", "Cliente", "Nombre cliente",
            "Recurso agrupado", "Descr. agrupado", "Venta circuito",
            "Días OPI Malla", "Reservas OPI Malla", "Días SMAP Grepsa", "Días circuito",
            "Nº línea", "Recurso", "Nombre recurso", "Zona", "Nombre zona",
            "Inicio línea", "Fin línea", "Días", "Nº reserva",
            "Precio tarifa teórica", "Importe teórico", "Descripción línea",
        ]
        hdr = base + month_cols
        ws_d.append(hdr)
        style_header(ws_d, 1, color)
        ws_d.row_dimensions[1].height = 32
        idxn = {h: i + 1 for i, h in enumerate(hdr)}
        money_n = {idxn[h] for h in (
            "Venta circuito", "Precio tarifa teórica", "Importe teórico", *month_cols
        )}
        date_n = {idxn["Inicio línea"], idxn["Fin línea"]}
        int_n = {idxn[h] for h in ("Nº línea", "Días", "Días OPI Malla", "Reservas OPI Malla", "Días SMAP Grepsa", "Días circuito")}
        for i, r in enumerate(data, start=2):
            for c, h in enumerate(base, start=1):
                v = r.get(h)
                ws_d.cell(i, c, float(v) if isinstance(v, Decimal) else v)
            for m in month_cols:
                v = r["_meses"].get(m)
                cell = ws_d.cell(i, idxn[m], float(v) if v else None)
                if v:
                    cell.fill = fill_mes
            ws_d.cell(i, idxn["Importe teórico"]).fill = fill_imp
        last = 1 + len(data)
        tot = last + 1
        for c in range(1, len(hdr) + 1):
            ws_d.cell(tot, c).fill = PatternFill("solid", fgColor=color)
            ws_d.cell(tot, c).font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        ws_d.cell(tot, 1, "TOTAL")
        for name in ("Días", "Importe teórico", *month_cols):
            col = idxn[name]
            letter = get_column_letter(col)
            if last >= 2:
                ws_d.cell(tot, col, f"=SUM({letter}2:{letter}{last})")
            ws_d.cell(tot, col).number_format = '#,##0.00' if name != "Días" else "0"
        if data:
            apply_body(ws_d, 2, last, money_n, date_n, int_n)
        ws_d.auto_filter.ref = f"A1:{get_column_letter(len(hdr))}{max(2, last)}"
        ws_d.freeze_panes = "C2"
        autosize(ws_d)
        ws_d.sheet_view.showGridLines = False
        ws_d.page_setup.orientation = "landscape"
        ws_d.page_setup.paperSize = ws_d.PAPERSIZE_A3
        ws_d.oddHeader.left.text = "&B" + name_d
        ws_d.oddFooter.left.text = footer
        ws_d.oddFooter.right.text = "Pág. &P / &N"

        ws_s = wb.create_sheet(name_s)
        sh = ["Proyecto", "Proyecto Malla", "Fecha inicio", "Fecha fin", "Descripción",
              "Líneas", "Días", "Venta circuito", "Importe teórico", *month_cols]
        ws_s.append(sh)
        style_header(ws_s, 1, color2)
        ws_s.row_dimensions[1].height = 32
        byj: dict[str, dict] = {}
        for r in data:
            j = r["Proyecto"]
            if j not in byj:
                byj[j] = {
                    "Proyecto": j, "Proyecto Malla": r["Proyecto Malla"],
                    "Fecha inicio": r["Inicio línea"], "Fecha fin": r["Fin línea"],
                    "Descripción": r["Descripción proyecto"], "Líneas": 0, "Días": 0,
                    "Venta circuito": r["Venta circuito"],
                    "Importe teórico": Decimal("0"),
                    "_meses": defaultdict(lambda: Decimal("0")),
                }
            rec = byj[j]
            rec["Líneas"] += 1
            rec["Días"] += r["Días"]
            rec["Importe teórico"] += r["Importe teórico"]
            if r["Inicio línea"] and (rec["Fecha inicio"] is None or r["Inicio línea"] < rec["Fecha inicio"]):
                rec["Fecha inicio"] = r["Inicio línea"]
            if r["Fin línea"] and (rec["Fecha fin"] is None or r["Fin línea"] > rec["Fecha fin"]):
                rec["Fecha fin"] = r["Fin línea"]
            for m, v in r["_meses"].items():
                rec["_meses"][m] += v
        idxs = {h: i + 1 for i, h in enumerate(sh)}
        money_s = {idxs[h] for h in (["Venta circuito", "Importe teórico"] + month_cols)}
        date_s = {idxs["Fecha inicio"], idxs["Fecha fin"]}
        int_s = {idxs["Líneas"], idxs["Días"]}
        for i, j in enumerate(sorted(byj), start=2):
            rec = byj[j]
            ws_s.cell(i, 1, rec["Proyecto"])
            ws_s.cell(i, 2, rec["Proyecto Malla"])
            ws_s.cell(i, 3, rec["Fecha inicio"])
            ws_s.cell(i, 4, rec["Fecha fin"])
            ws_s.cell(i, 5, rec["Descripción"])
            ws_s.cell(i, 6, rec["Líneas"])
            ws_s.cell(i, 7, rec["Días"])
            ws_s.cell(i, 8, float(rec["Venta circuito"]))
            ws_s.cell(i, 9, float(rec["Importe teórico"]))
            ws_s.cell(i, 9).fill = fill_imp
            for m in month_cols:
                v = rec["_meses"].get(m)
                cell = ws_s.cell(i, idxs[m], float(v) if v else None)
                if v:
                    cell.fill = fill_mes
        last_s = 1 + len(byj)
        tot_s = last_s + 1
        for c in range(1, len(sh) + 1):
            ws_s.cell(tot_s, c).fill = PatternFill("solid", fgColor=color2)
            ws_s.cell(tot_s, c).font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        ws_s.cell(tot_s, 1, "TOTAL")
        for name in ("Líneas", "Días", "Importe teórico", *month_cols):
            col = idxs[name]
            letter = get_column_letter(col)
            if last_s >= 2:
                ws_s.cell(tot_s, col, f"=SUM({letter}2:{letter}{last_s})")
            ws_s.cell(tot_s, col).number_format = '#,##0.00' if name not in ("Líneas", "Días") else "0"
        if byj:
            apply_body(ws_s, 2, last_s, money_s, date_s, int_s)
        ws_s.auto_filter.ref = f"A1:{get_column_letter(len(sh))}{max(2, last_s)}"
        ws_s.freeze_panes = "C2"
        autosize(ws_s)
        ws_s.column_dimensions["E"].width = 42
        ws_s.sheet_view.showGridLines = False
        ws_s.page_setup.orientation = "landscape"
        ws_s.oddHeader.left.text = "&B" + name_s
        ws_s.oddFooter.left.text = footer
        ws_s.oddFooter.right.text = "Pág. &P / &N"
        return ws_d, ws_s

    ws3, ws4 = emit_pair(
        "No facturadas",
        "Resumen no facturado",
        nf_rows,
        "C65911",
        "833C0C",
        "PVP circuito Malla × días SMAP / (días OPI Malla + días SMAP Grepsa)",
    )

    # Keep Criterio as last sheet
    wb._sheets = [ws1, ws2, ws3, ws4, ws0]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    dest = out_path
    try:
        wb.save(dest)
    except PermissionError:
        dest = Path.home() / "Desktop" / f"Parking_Grepsa_teorico_varios_{year}_v2.xlsx"
        wb.save(dest)
    total = sum((r["Importe teórico"] for r in rows), Decimal("0"))
    total_nf = sum((r["Importe teórico"] for r in nf_rows), Decimal("0"))
    print(f"OK {dest}")
    print(f"Proyectos={len(by_job)} Lineas={len(rows)} Importe={total}")
    print(f"NoFacturados={len({r['Proyecto'] for r in nf_rows})} LineasNF={len(nf_rows)} ImporteNF={total_nf}")


if __name__ == "__main__":
    import sys
    years = [int(a) for a in sys.argv[1:]] or [2026]
    for y in years:
        main(y)
