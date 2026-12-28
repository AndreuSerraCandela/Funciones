# -*- coding: utf-8 -*-
"""Ventas / facturas PR26-I0398 — solo lectura."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
PROY = "PR26-I0398"
MALLA_PROY = "PR26-M1395"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
ORIGEN_COL = "Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182"


def br(name: str) -> str:
    return f"[{name}]"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def job_cols(cur, table: str) -> tuple[str, str | None]:
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND c.name IN ('Job No_', 'Job No.')
        """,
        table,
    )
    names = {r[0] for r in cur.fetchall()}
    return (
        "Job No." if "Job No." in names else "Job No_",
        "Job No_" if "Job No_" in names else None,
    )


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()

    companies = ["Ibiza Publicidad, S_A_", "Malla Publicidad", "Grepsa"]

    print("=== FACTURAS VENTA CONTABILIZADAS (Job proyecto) ===")
    for co in companies:
        sih = f"{co}$Sales Invoice Header${APP}"
        sil = f"{co}$Sales Invoice Line${APP}"
        try:
            job1, job2 = job_cols(cur, sil)
            where = f"l.{br(job1)} = ?"
            params: list = [PROY]
            if job2 and job2 != job1:
                where += f" OR l.{br(job2)} = ?"
                params.append(PROY)
            cur.execute(
                f"""
                SELECT h.{br('No_')}, h.{br('Posting Date')}, h.{br('Sell-to Customer No_')},
                       h.{br('External Document No_')}, SUM(l.{br('Amount')}) AS total
                FROM [{sih}] h
                JOIN [{sil}] l ON l.{br('Document No_')} = h.{br('No_')}
                WHERE {where}
                GROUP BY h.{br('No_')}, h.{br('Posting Date')}, h.{br('Sell-to Customer No_')},
                         h.{br('External Document No_')}
                ORDER BY h.{br('No_')}
                """,
                params,
            )
            rows = cur.fetchall()
            if rows:
                print(f"--- {co} ---")
                for r in rows:
                    print(" ", r)
        except pyodbc.Error as ex:
            print(f"  {co}: {ex.args[0][:100]}")

    print("\n=== FACTURAS VENTA Malla (PR26-M1395 o Proyecto Origen I0398) ===")
    co = "Malla Publicidad"
    sih = f"{co}$Sales Invoice Header${APP}"
    sil = f"{co}$Sales Invoice Line${APP}"
    sile = f"{co}$Sales Invoice Line${EXT}$ext"
    job1, job2 = job_cols(cur, sil)
    jobs = [MALLA_PROY, PROY]
    where_parts = [f"l.{br(job1)} IN (?, ?)"]
    params = list(jobs)
    if job2 and job2 != job1:
        where_parts.append(f"l.{br(job2)} IN (?, ?)")
        params.extend(jobs)
    where_parts.append(f"le.{br(ORIGEN_COL)} = ?")
    params.append(PROY)
    cur.execute(
        f"""
        SELECT h.{br('No_')}, h.{br('Posting Date')}, l.{br('Line No_')},
               l.{br(job1)}, l.{br('No_')}, l.{br('Description')}, l.{br('Amount')},
               le.{br(ORIGEN_COL)}
        FROM [{sih}] h
        JOIN [{sil}] l ON l.{br('Document No_')} = h.{br('No_')}
        LEFT JOIN [{sile}] le ON le.{br('Document No_')} = l.{br('Document No_')}
            AND le.{br('Line No_')} = l.{br('Line No_')}
        WHERE {' OR '.join(where_parts)}
        ORDER BY h.{br('No_')}, l.{br('Line No_')}
        """,
        params,
    )
    rows = cur.fetchall()
    print(f"  total líneas: {len(rows)}")
    by_inv: dict = {}
    for r in rows:
        by_inv.setdefault(r[0], []).append(r)
    for inv, lines in sorted(by_inv.items()):
        total = sum(x[6] or 0 for x in lines)
        print(f"  {inv} posting={lines[0][1]} lines={len(lines)} importe={total:.2f}")

    print("\n=== PEDIDOS / ENVÍOS VENTA IBIZA ===")
    co = "Ibiza Publicidad, S_A_"
    for doc_type, label in ((1, "Order"), (5, "Invoice")):
        sh = f"{co}$Sales Header${APP}"
        sl = f"{co}$Sales Line${APP}"
        job1, job2 = job_cols(cur, sl)
        where = f"l.{br(job1)} = ?"
        params = [PROY]
        if job2 and job2 != job1:
            where += f" OR l.{br(job2)} = ?"
            params.append(PROY)
        cur.execute(
            f"""
            SELECT h.{br('No_')}, h.{br('Document Type')}, h.{br('Sell-to Customer No_')},
                   l.{br('Line No_')}, l.{br('No_')}, l.{br('Description')},
                   l.{br('Quantity')}, l.{br('Quantity Invoiced')}, l.{br('Amount')}
            FROM [{sh}] h
            JOIN [{sl}] l ON l.{br('Document Type')} = h.{br('Document Type')}
                AND l.{br('Document No_')} = h.{br('No_')}
            WHERE h.{br('Document Type')} = ? AND ({where})
            ORDER BY h.{br('No_')}, l.{br('Line No_')}
            """,
            [doc_type] + params,
        )
        rows = cur.fetchall()
        if rows:
            print(f"  {label} ({len(rows)} líneas):")
            for r in rows[:20]:
                print("   ", r)

    print("\n=== FACTURAS VENTA IBIZA (detalle) ===")
    sih = f"Ibiza Publicidad, S_A_$Sales Invoice Header${APP}"
    sil = f"Ibiza Publicidad, S_A_$Sales Invoice Line${APP}"
    sile = f"Ibiza Publicidad, S_A_$Sales Invoice Line${EXT}$ext"
    job1, _ = job_cols(cur, sil)
    cur.execute(
        f"""
        SELECT h.{br('No_')}, h.{br('Posting Date')}, l.{br('Line No_')},
               l.{br(job1)}, l.{br('No_')}, l.{br('Description')}, l.{br('Amount')},
               le.{br(ORIGEN_COL)}
        FROM [{sih}] h
        JOIN [{sil}] l ON l.{br('Document No_')} = h.{br('No_')}
        LEFT JOIN [{sile}] le ON le.{br('Document No_')} = l.{br('Document No_')}
            AND le.{br('Line No_')} = l.{br('Line No_')}
        WHERE l.{br(job1)} = ? OR le.{br(ORIGEN_COL)} = ?
        ORDER BY h.{br('No_')}, l.{br('Line No_')}
        """,
        PROY,
        PROY,
    )
    ibiza_inv_lines = cur.fetchall()
    print(f"  líneas: {len(ibiza_inv_lines)}")
    for r in ibiza_inv_lines:
        print(" ", r)

    print("\n=== CONTABILIDAD VENTA — dim2 por factura ===")
    gle_ib = f"Ibiza Publicidad, S_A_$G_L Entry${APP}"
    gle_ma = f"Malla Publicidad$G_L Entry${APP}"
    ibiza_docs = sorted({r[0] for r in ibiza_inv_lines})
    malla_docs = sorted(by_inv.keys())
    res_ib = f"Ibiza Publicidad, S_A_$Resource${APP}"

    def reparto_gle(gle_table: str, doc: str, co_label: str) -> None:
        cur.execute(
            f"""
            SELECT {br('Global Dimension 2 Code')}, COUNT(*), SUM({br('Amount')})
            FROM [{gle_table}]
            WHERE {br('Document No_')} = ? AND {br('G_L Account No_')} LIKE '7%'
            GROUP BY {br('Global Dimension 2 Code')}
            ORDER BY {br('Global Dimension 2 Code')}
            """,
            doc,
        )
        rows = cur.fetchall()
        dim2s = [r[0] for r in rows if r[0]]
        not_21 = [d for d in dim2s if not str(d).startswith("21-")]
        print(f"  {co_label} {doc}: ingresos dim2 count={len(dim2s)} no-21={not_21[:10]}")
        for r in rows[:15]:
            print(f"    dim2={r[0]} n={r[1]} amt={r[2]}")

    for doc in ibiza_docs:
        reparto_gle(gle_ib, doc, "Ibiza")
    for doc in malla_docs:
        reparto_gle(gle_ma, doc, "Malla")

    print("\n=== Comparar: albarán compra ALCO26-0769 dim2 vs venta Ibiza ===")
    cur.execute(
        f"""
        SELECT {br('Global Dimension 2 Code')}, COUNT(*), SUM({br('Amount')})
        FROM [{gle_ib}]
        WHERE {br('Document No_')} = 'ALCO26-0769' AND {br('G_L Account No_')} = '600000001'
        GROUP BY {br('Global Dimension 2 Code')}
        ORDER BY {br('Global Dimension 2 Code')}
        """
    )
    compra_dims = {r[0] for r in cur.fetchall()}
    print("  compra 600 coste dims:", sorted(d for d in compra_dims if d))
    for doc in ibiza_docs[:3]:
        cur.execute(
            f"""
            SELECT DISTINCT {br('Global Dimension 2 Code')}
            FROM [{gle_ib}]
            WHERE {br('Document No_')} = ? AND {br('G_L Account No_')} LIKE '7%'
            """,
            doc,
        )
        venta_dims = {r[0] for r in cur.fetchall()}
        inter = compra_dims & venta_dims
        print(f"  venta {doc} dim2 intersección con compra:", sorted(d for d in inter if d))

    print("\n=== Job planning venta Ibiza (Type=3 Billing) ===")
    jpl = f"Ibiza Publicidad, S_A_$Job Planning Line${APP}"
    cur.execute(
        f"""
        SELECT {br('Line No_')}, {br('Type')}, {br('No_')}, {br('Description')},
               {br('Unit Price')}, {br('Total Price')}, {br('Line Amount')}
        FROM [{jpl}]
        WHERE {br('Job No_')} = ? AND {br('Type')} = 2
        ORDER BY {br('Line No_')}
        """,
        PROY,
    )
    for r in cur.fetchall():
        print(" ", r)

    cn.close()


if __name__ == "__main__":
    main()