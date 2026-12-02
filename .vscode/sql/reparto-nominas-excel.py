# -*- coding: utf-8 -*-
"""Exporta % reparto nóminas por empleado y empresa destino → Excel."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pyodbc
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

ENV_PATH = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP_PERSONAL = "1e9ad503-229c-4aba-9116-e55e8281985a"
STD = "437dbf0e-84ff-417a-965d-ed2bb9650972"
COMPANY = "Malla Publicidad"
# DataPerCompany=false → tabla compartida sin prefijo de empresa
TABLE = f"[Nominas Detalle${APP_PERSONAL}]"
EMP_TABLE = f"[{COMPANY}$Employee${STD}]"

# Octubre por defecto (ajustar año si hace falta)
YEAR = 2026
MONTH = 10
NUMERO_NOMINA = 0
OUT = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\sql\reparto-nominas-octubre.xlsx")


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def connect(env: dict[str, str]):
    return pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
        f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};"
        "TrustServerCertificate=yes;",
        timeout=60,
    )


def col_exists(cur, table: str, col: str) -> bool:
    cur.execute(
        """
        SELECT 1 FROM sys.columns c
        INNER JOIN sys.objects o ON c.object_id = o.object_id
        WHERE o.name = ? AND c.name = ?
        """,
        table.split("$")[-1].replace("[", "").replace("]", ""),
        col,
    )
    # fallback: information_schema
    bare = table.replace("[", "").replace("]", "")
    cur.execute(
        "SELECT 1 FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = ? AND COLUMN_NAME = ?",
        bare,
        col,
    )
    return cur.fetchone() is not None


def fetch_rows(cur, d_ini: date, d_fin: date) -> list[dict]:
    sql = f"""
    SELECT
        n.[Empresa],
        n.[Fecha],
        n.[Empleado],
        n.[Departamento],
        COALESCE(NULLIF(RTRIM(ISNULL(e.[First Name], '') + ' ' + ISNULL(e.[Last Name], '')), ''), e.[Search Name], n.[Empleado]) AS NombreEmpleado,
        n.[Coste],
        n.[Procentaje Total],
        n.[Empresas a repartir],
        n.[Empresa 1], n.[Procentaje Empresa 1],
        n.[Empresa 2], n.[Procentaje Empresa 2],
        n.[Empresa 3], n.[Procentaje Empresa 3],
        n.[Empresa 4], n.[Procentaje Empresa 4],
        n.[Empresa 5], n.[Procentaje Empresa 5],
        n.[Empresa 6], n.[Procentaje Empresa 6],
        n.[Empresa 7], n.[Procentaje Empresa 7],
        n.[Empresa 8], n.[Procentaje Empresa 8],
        n.[Empresa 9], n.[Procentaje Empresa 9],
        n.[Empresa 10], n.[Procentaje Empresa 10]
    FROM {TABLE} n
    LEFT JOIN {EMP_TABLE} e ON e.[No_] = n.[Empleado]
    WHERE n.[Fecha] >= ? AND n.[Fecha] <= ?
      AND n.[Numero] = ?
      AND RTRIM(ISNULL(n.[Empleado], '')) <> ''
    ORDER BY n.[Fecha], n.[Empleado]
    """
    cur.execute(sql, d_ini, d_fin, NUMERO_NOMINA)
    cols = [d[0] for d in cur.description]
    rows: list[dict] = []
    for rec in cur.fetchall():
        rows.append(dict(zip(cols, rec)))
    return rows


def to_long(rows: list[dict]) -> list[dict]:
    long_rows: list[dict] = []
    for r in rows:
        emp_nom = (r.get("Empleado") or "").strip()
        for i in range(1, 11):
            dest = (r.get(f"Empresa {i}") or "").strip()
            pct = r.get(f"Procentaje Empresa {i}")
            if not dest or pct is None or float(pct) == 0:
                continue
            long_rows.append(
                {
                    "EmpresaNomina": (r.get("Empresa") or "").strip(),
                    "Fecha": r.get("Fecha"),
                    "Empleado": emp_nom,
                    "Nombre": (r.get("NombreEmpleado") or "").strip(),
                    "Departamento": (r.get("Departamento") or "").strip(),
                    "EmpresaDestino": dest,
                    "Porcentaje": float(pct),
                    "CosteNomina": float(r.get("Coste") or 0),
                    "CosteRepartido": round(float(r.get("Coste") or 0) * float(pct) / 100, 2),
                    "PctTotalFila": float(r.get("Procentaje Total") or 0),
                }
            )
    return long_rows


def sheet_title(name: str, used: set[str]) -> str:
    bad = '[]:*?/\\'
    title = "".join(ch for ch in name if ch not in bad).strip() or "Empresa"
    title = title[:31]
    base = title
    n = 2
    while title.lower() in used:
        suffix = f" {n}"
        title = (base[: 31 - len(suffix)] + suffix)
        n += 1
    used.add(title.lower())
    return title


def style_header(ws, ncols: int):
    header_fill = PatternFill("solid", fgColor="1F4E79")
    hdr_font = Font(color="FFFFFF", bold=True)
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = header_fill
        cell.font = hdr_font


def write_excel(rows: list[dict], long_rows: list[dict], pivot_rows: list[dict], out: Path, d_ini: date, d_fin: date):
    wb = Workbook()
    used_titles: set[str] = set()

    ws2 = wb.active
    ws2.title = "Matriz empleado x empresa"
    used_titles.add(ws2.title.lower())
    # Matriz: cada empleado suma 100 %. La empresa donde está el empleado recibe 100 − % repartido a otras.
    matriz: dict[tuple[str, str], dict] = {}
    for r in rows:
        emp = (r.get("Empleado") or "").strip()
        propia = (r.get("Empresa") or "").strip()
        nombre = (r.get("NombreEmpleado") or "").strip()
        departamento = (r.get("Departamento") or "").strip()
        asignado: dict[str, float] = {}
        for i in range(1, 11):
            dest = (r.get(f"Empresa {i}") or "").strip()
            pct = r.get(f"Procentaje Empresa {i}")
            if not dest or pct is None or float(pct) == 0:
                continue
            if dest.casefold() == propia.casefold():
                continue
            asignado[dest] = asignado.get(dest, 0) + float(pct)
        asignado[propia] = round(100 - sum(asignado.values()), 2)
        matriz[(emp, propia)] = {"nombre": nombre, "departamento": departamento, "empresa": propia, "pct": asignado}

    if matriz:
        empresas = sorted({c for m in matriz.values() for c in m["pct"]} | {m["empresa"] for m in matriz.values()})
        ws2.append(["Empleado", "Nombre", "Departamento", "Empresa"] + empresas + ["Total"])
        style_header(ws2, 4 + len(empresas) + 1)
        for emp, propia in sorted(matriz):
            m = matriz[(emp, propia)]
            valores = [m["pct"].get(c, "") for c in empresas]
            total = round(sum(v for v in valores if v != ""), 2)
            ws2.append([emp, m["nombre"], m["departamento"], m["empresa"]] + valores + [total])
        ws2.freeze_panes = "D2"

    # Una hoja por empresa de la nómina. Columna propia = 100 − % asignado a otras empresas.
    by_company: dict[str, list[dict]] = {}
    for r in rows:
        by_company.setdefault((r.get("Empresa") or "").strip(), []).append(r)

    for empresa in sorted(by_company):
        lineas = by_company[empresa]
        destinos: set[str] = set()
        for r in lineas:
            for i in range(1, 11):
                dest = (r.get(f"Empresa {i}") or "").strip()
                pct = r.get(f"Procentaje Empresa {i}")
                if dest and dest.casefold() != empresa.casefold() and pct is not None and float(pct) != 0:
                    destinos.add(dest)
        dest_cols = sorted(destinos)
        headers = ["Empleado", "Nombre", "Departamento"] + dest_cols + [empresa]
        ws = wb.create_sheet(sheet_title(empresa, used_titles))
        ws.append(headers)
        style_header(ws, len(headers))
        for r in sorted(lineas, key=lambda x: ((x.get("Empleado") or ""), (x.get("NombreEmpleado") or ""))):
            asignado: dict[str, float] = {}
            for i in range(1, 11):
                dest = (r.get(f"Empresa {i}") or "").strip()
                pct = r.get(f"Procentaje Empresa {i}")
                if not dest or pct is None or float(pct) == 0:
                    continue
                if dest.casefold() == empresa.casefold():
                    continue
                asignado[dest] = asignado.get(dest, 0) + float(pct)
            propio = round(100 - sum(asignado.values()), 2)
            ws.append(
                [(r.get("Empleado") or "").strip(), (r.get("NombreEmpleado") or "").strip(), (r.get("Departamento") or "").strip()]
                + [asignado.get(d, "") for d in dest_cols]
                + [propio]
            )

    ws = wb.create_sheet("Detalle")
    headers = ["Empresa nómina", "Fecha", "Empleado", "Nombre", "Departamento", "Empresa destino", "%"]
    ws.append(headers)
    style_header(ws, len(headers))
    for r in long_rows:
        ws.append(
            [
                r["EmpresaNomina"],
                r["Fecha"],
                r["Empleado"],
                r["Nombre"],
                r["Departamento"],
                r["EmpresaDestino"],
                r["Porcentaje"],
            ]
        )

    ws3 = wb.create_sheet("Info")
    ws3.append(["Periodo", f"{d_ini.isoformat()} .. {d_fin.isoformat()}"])
    ws3.append(["Número nómina", NUMERO_NOMINA])
    ws3.append(["Hojas por empresa", len(by_company)])
    ws3.append(["Nota", "En cada hoja de empresa, la última columna es la propia empresa: 100 − % repartido a otras."])

    for sheet in wb.worksheets:
        for col in range(1, sheet.max_column + 1):
            sheet.column_dimensions[get_column_letter(col)].width = 22

    wb.save(out)


def main():
    env = load_env(ENV_PATH)
    d_ini = date(YEAR, MONTH, 1)
    if MONTH == 12:
        d_fin = date(YEAR, 12, 31)
    else:
        d_fin = date(YEAR, MONTH + 1, 1).replace(day=1)
        from datetime import timedelta

        d_fin = d_fin - timedelta(days=1)

    cn = connect(env)
    cur = cn.cursor()
    try:
        rows = fetch_rows(cur, d_ini, d_fin)
    except pyodbc.Error as ex:
        cur.execute(
            "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME LIKE N'%Nominas%Detalle%' ORDER BY 1"
        )
        names = [r[0] for r in cur.fetchall()]
        cn.close()
        raise SystemExit(f"Error SQL: {ex}\nTablas candidatas: {names}") from ex
    cn.close()

    long_rows = to_long(rows)
    pivot_rows = [
        {
            "Empleado": r["Empleado"],
            "Nombre": r["Nombre"],
            "EmpresaDestino": r["EmpresaDestino"],
            "Porcentaje": r["Porcentaje"],
        }
        for r in long_rows
    ]
    write_excel(rows, long_rows, pivot_rows, OUT, d_ini, d_fin)
    print(f"OK: {len(long_rows)} líneas -> {OUT}")


if __name__ == "__main__":
    main()