# -*- coding: utf-8 -*-
"""Asientos del diario Nóminas de la corrección 31/10/2026 (nº 1), por empresa."""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import pyodbc
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ENV_PATH = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "1e9ad503-229c-4aba-9116-e55e8281985a"
STD = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MASTER = "Malla Publicidad"
NOM = f"[Nominas Detalle${APP}]"
CONF = f"[{MASTER}$Nominas Configuración${APP}]"
EMP = f"[{MASTER}$Employee${STD}]"
EMP_EXT = f"[{MASTER}$Employee${STD}$ext]"
OUT = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\asientos-correccion-malla-serv-tecnicos-31102026.xlsx")
EMPRESA_FILTRO = "Malla de serv. técnicos"
PREFIJOS_CUENTA = ("4751", "476", "640", "642")
Q2 = Decimal("0.01")

# concepto config -> columna SQL si el nombre no coincide
CONF_COL = {
    "Devengado": "Devengado",
    "IRPF": "IRPF",
    "S.S Obrero": "S_S Obrero",
    "SS Empresa": "SS empresa",
    "SS Empresa 2": "SS empresa 2",
    "Enfermedad Accidente": "Enfermedad Accidente",
    "Enfermedad Accidente 2": "Enfermedad Accidente 2",
    "Personal": "Personal",
    "Bonificación": "Bonificación",
    "Bonificación Fundae": "Bonificación Fundae",
    "Kms": "KmS",
    "Especie Debe": "Especie Debe",
    "Especie Haber": "Especie Haber",
    "Dieta": "Dieta",
    "Anticipos": "Anticipos",
    "Prestamo": "Prestamo",
    "Embargos": "Embargos",
}


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def d(v) -> Decimal:
    if v is None:
        return Decimal("0")
    return Decimal(str(v)).quantize(Q2, rounding=ROUND_HALF_UP)


def sql_company(name: str) -> str:
    return name.replace(".", "_")


def connect(env: dict[str, str]):
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
        f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};"
        "TrustServerCertificate=yes;",
        timeout=90,
    )


def fetch_map(cur, sql: str, params=()) -> dict:
    cur.execute(sql, params)
    cols = [c[0] for c in cur.description]
    row = cur.fetchone()
    return dict(zip(cols, row)) if row else {}


def cuenta_config(cur, cache: dict, empresa: str, empleado: str, concepto: str) -> str:
    key = (empresa, empleado, concepto)
    if key in cache:
        return cache[key]
    col = CONF_COL[concepto]
    cuenta = ""
    for emp_key, texto in ((empresa, empleado), ("", empleado), (empresa, ""), ("", "")):
        row = fetch_map(
            cur,
            f"SELECT [{col}] AS Cta FROM {CONF} WHERE [Empresa] = ? AND [Texto] = ?",
            (emp_key, texto),
        )
        if row and (row.get("Cta") or "").strip():
            cuenta = row["Cta"].strip()
            break
    cache[key] = cuenta
    return cuenta


def cuenta_gl_empleado(cur, cache: dict, empresa: str, empleado: str, concepto: str, ficha: str, grupo: str) -> str:
    if ficha:
        return ficha
    if grupo:
        col = {
            "Anticipos": "Cuenta Anticipos",
            "Prestamo": "Cuenta Prestamo",
            "Embargos": "Cuenta Embargos",
            "Personal": "Cuenta Personal",
        }[concepto]
        table = f"[{sql_company(empresa)}$Employee Posting Group${STD}$ext]"
        row = fetch_map(cur, f"SELECT [{col}${APP}] AS Cta FROM {table} WHERE [Code] = ?", (grupo,))
        if row and (row.get("Cta") or "").strip():
            return row["Cta"].strip()
    return cuenta_config(cur, cache, empresa, empleado, concepto)


def nombre_cuenta(cur, cache: dict, empresa: str, cuenta: str) -> str:
    if not cuenta:
        return ""
    key = (empresa, cuenta)
    if key in cache:
        return cache[key]
    table = f"[{sql_company(empresa)}$G_L Account${STD}]"
    try:
        row = fetch_map(cur, f"SELECT [Name] FROM {table} WHERE [No_] = ?", (cuenta,))
    except pyodbc.Error:
        row = {}
    name = (row.get("Name") or "").strip() if row else ""
    cache[key] = name
    return name


def sheet_title(name: str, used: set[str]) -> str:
    bad = "[]:*?/\\"
    title = "".join(ch for ch in name if ch not in bad).strip() or "Empresa"
    title = title[:31]
    base = title
    n = 2
    while title.lower() in used:
        suffix = f" {n}"
        title = base[: 31 - len(suffix)] + suffix
        n += 1
    used.add(title.lower())
    return title


def main():
    env = load_env(ENV_PATH)
    cn = connect(env)
    cur = cn.cursor()
    cur.execute(
        f"""
        SELECT n.*, 
               RTRIM(ISNULL(e.[First Name], '') + ' ' + ISNULL(e.[Last Name], '')) AS Nombre,
               e.[Global Dimension 1 Code] AS Dim1,
               e.[Global Dimension 2 Code] AS Dim2,
               e.[Employee Posting Group] AS Grupo,
               x.[Anticipos${APP}] AS CtaAnticipos,
               x.[Prestamo${APP}] AS CtaPrestamo,
               x.[Embargos${APP}] AS CtaEmbargos,
               x.[Personal${APP}] AS CtaPersonal
        FROM {NOM} n
        LEFT JOIN {EMP} e ON e.[No_] = n.[Empleado]
        LEFT JOIN {EMP_EXT} x ON x.[No_] = n.[Empleado]
        WHERE n.[Numero] = 1 AND n.[Fecha] = '20261031'
          AND RTRIM(ISNULL(n.[Empleado], '')) <> ''
        ORDER BY n.[Empresa], n.[Empleado]
        """
    )
    cols = [c[0] for c in cur.description]
    filas = [dict(zip(cols, r)) for r in cur.fetchall()]
    cfg_cache: dict = {}
    name_cache: dict = {}

    lineas: list[dict] = []

    def add(empresa, empleado, nombre, concepto, cuenta, debe, haber, dim1="", dim2=""):
        debe, haber = d(debe), d(haber)
        if debe < 0:
            haber += -debe
            debe = Decimal("0")
        if haber < 0:
            debe += -haber
            haber = Decimal("0")
        if debe == 0 and haber == 0:
            return
        lineas.append(
            {
                "Empresa": empresa,
                "Empleado": empleado,
                "Nombre": nombre,
                "Concepto": concepto,
                "Cuenta": cuenta,
                "NombreCuenta": nombre_cuenta(cur, name_cache, empresa, cuenta),
                "Debe": debe,
                "Haber": haber,
                "Dim1": dim1 or "",
                "Dim2": dim2 or "",
            }
        )

    for r in filas:
        empresa = (r["Empresa"] or "").strip()
        emp = (r["Empleado"] or "").strip()
        nombre = (r["Nombre"] or "").strip()
        dim1 = (r["Dim1"] or "").strip()
        dim2 = (r["Dim2"] or "").strip()
        grupo = (r["Grupo"] or "").strip()

        def cta(concepto: str) -> str:
            return cuenta_config(cur, cfg_cache, empresa, emp, concepto)

        def cta_emp(concepto: str, ficha: str) -> str:
            return cuenta_gl_empleado(cur, cfg_cache, empresa, emp, concepto, (ficha or "").strip(), grupo)

        dev = d(r["Devengado"])
        kms = d(r["Kms"])
        especie = d(r["Dto_ Especie"])
        dieta = d(r["Dieta"])
        ss_emp = d(r["SS empresa"])
        enf = d(r["Enfermedad Accidente"])
        bonif = d(r["Bonificación"])
        fundae = d(r["Bonificación Fundae"])
        ss_obr = d(r["S_S Obrero"])
        irpf = d(r["IRPF"])
        anticipos = d(r["Anticipos"])
        embargos = d(r["Embargos"])
        prestamo = d(r.get("Prestamo") or 0)
        personal = d(r["Personal"])

        add(empresa, emp, nombre, "Devengado", cta("Devengado"), dev - kms - especie - dieta, 0, dim1, dim2)
        add(empresa, emp, nombre, "Kms", cta("Kms"), kms, 0, dim1, dim2)
        add(empresa, emp, nombre, "Especie", cta("Especie Debe"), especie, 0, dim1, dim2)
        add(empresa, emp, nombre, "Especie", cta("Especie Haber"), 0, especie, dim1, dim2)
        add(empresa, emp, nombre, "Dieta", cta("Dieta"), dieta, 0, dim1, dim2)
        add(empresa, emp, nombre, "Anticipos", cta_emp("Anticipos", r["CtaAnticipos"]), 0, anticipos)
        add(empresa, emp, nombre, "Préstamo", cta_emp("Prestamo", r["CtaPrestamo"]), 0, prestamo)
        add(empresa, emp, nombre, "Embargos", cta_emp("Embargos", r["CtaEmbargos"]), 0, embargos)
        add(empresa, emp, nombre, "Bonificación", cta("Bonificación"), 0, bonif, dim1, dim2)
        add(empresa, emp, nombre, "Bonificación Fundae", cta("Bonificación Fundae"), 0, fundae, dim1, dim2)
        add(empresa, emp, nombre, "SS empresa", cta("SS Empresa"), ss_emp, 0, dim1, dim2)
        add(empresa, emp, nombre, "Enfermedad accidente", cta("Enfermedad Accidente"), 0, enf)
        add(empresa, emp, nombre, "Enfermedad accidente", cta("Enfermedad Accidente 2"), enf, 0)
        add(empresa, emp, nombre, "S.S. obrero", cta("S.S Obrero"), 0, ss_obr)
        add(empresa, emp, nombre, "IRPF", cta("IRPF"), 0, irpf)
        add(empresa, emp, nombre, "Personal", cta_emp("Personal", r["CtaPersonal"]), 0, personal - especie - dieta)
        add(empresa, emp, nombre, "SS empresa", cta("SS Empresa 2"), 0, ss_emp - bonif - fundae)

    cn.close()

    lineas = [
        ln
        for ln in lineas
        if ln["Empresa"] == EMPRESA_FILTRO and ln["Cuenta"].startswith(PREFIJOS_CUENTA)
    ]
    print("Cuentas en la hoja:", sorted({ln["Cuenta"] for ln in lineas}))

    wb = Workbook()
    used = set()
    header_fill = PatternFill("solid", fgColor="1F4E79")
    hdr_font = Font(color="FFFFFF", bold=True)
    total_fill = PatternFill("solid", fgColor="D6DCE4")
    thin = Border(
        left=Side(style="thin", color="D9D9D9"),
        right=Side(style="thin", color="D9D9D9"),
        top=Side(style="thin", color="D9D9D9"),
        bottom=Side(style="thin", color="D9D9D9"),
    )
    headers = ["Cuenta", "Nombre cuenta", "Empleado", "Nombre", "Concepto", "Debe", "Haber", "Departamento", "Programa"]

    def paint(ws):
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.fill = header_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center")
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
            for cell in row:
                cell.border = thin
            row[5].number_format = '#,##0.00'
            row[6].number_format = '#,##0.00'
        for col, width in enumerate([14, 42, 14, 32, 24, 14, 14, 16, 16], start=1):
            ws.column_dimensions[get_column_letter(col)].width = width
        ws.auto_filter.ref = f"A1:I{ws.max_row}"
        ws.freeze_panes = "A2"
        ws.page_setup.orientation = "landscape"
        ws.page_setup.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_view.showGridLines = False
        ws.oddHeader.left.text = "Corrección nómina 31/10/2026"
        ws.oddFooter.right.text = "Página &P de &N"

    by_emp: dict[str, list[dict]] = defaultdict(list)
    for ln in lineas:
        by_emp[ln["Empresa"]].append(ln)

    resumen = wb.active
    resumen.title = "Resumen"
    used.add("resumen")
    resumen.append(["Empresa", "Líneas", "Debe", "Haber", "Diferencia"])
    for c in range(1, 6):
        resumen.cell(row=1, column=c).fill = header_fill
        resumen.cell(row=1, column=c).font = hdr_font

    for empresa in sorted(by_emp):
        rows = by_emp[empresa]
        ws = wb.create_sheet(sheet_title(empresa, used))
        ws.append(headers)
        debe = haber = Decimal("0")
        for ln in rows:
            ws.append([ln["Cuenta"], ln["NombreCuenta"], ln["Empleado"], ln["Nombre"], ln["Concepto"], float(ln["Debe"]), float(ln["Haber"]), ln["Dim1"], ln["Dim2"]])
            debe += ln["Debe"]
            haber += ln["Haber"]
        total_row = ws.max_row + 1
        ws.append(["", "", "", "", "Total", float(debe), float(haber), "", ""])
        for c in range(1, 10):
            ws.cell(row=total_row, column=c).font = Font(bold=True)
            ws.cell(row=total_row, column=c).fill = total_fill
        paint(ws)
        resumen.append([empresa, len(rows), float(debe), float(haber), float(debe - haber)])

    for col, width in enumerate([36, 12, 16, 16, 16], start=1):
        resumen.column_dimensions[get_column_letter(col)].width = width
    for row in resumen.iter_rows(min_row=2, max_row=resumen.max_row, min_col=3, max_col=5):
        for cell in row:
            cell.number_format = '#,##0.00'
    resumen.freeze_panes = "A2"
    resumen.page_setup.orientation = "landscape"
    resumen.page_setup.fitToPage = True
    resumen.page_setup.fitToWidth = 1
    resumen.page_setup.fitToHeight = 1
    resumen.page_setup.paperSize = resumen.PAPERSIZE_A4
    resumen.sheet_view.showGridLines = False

    info = wb.create_sheet("Info")
    info.append(["Qué es", "Diario que genera Registrar de la nómina de corrección nº 1 con fecha 31/10/2026, en la empresa de cada nómina."])
    info.append(["Empleados", str(len(filas))])
    info.append(["Líneas", str(len(lineas))])
    info.append(["Cuenta de personal", "Ficha del empleado en Malla Publicidad; si está vacía, Employee Posting Group de la empresa del asiento; si no, configuración de nóminas."])
    info.append(["Nota", "El reparto entre empresas usa el coste. En esta corrección el coste es prácticamente cero; el asiento es el ajuste de la cuenta de personal (y, en dos líneas, céntimos de devengado y SS)."])
    info.column_dimensions["A"].width = 28
    info.column_dimensions["B"].width = 120

    del wb["Resumen"]
    del wb["Info"]
    wb.save(OUT)
    print(f"OK {len(lineas)} líneas -> {OUT}")


if __name__ == "__main__":
    main()