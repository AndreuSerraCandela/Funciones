# -*- coding: utf-8 -*-
"""Borra la segunda tanda de borradores MPC26-01595 (venta Malla + compra Ibiza).

Solo documentos sin registrar, creados el 11/12/2026 a las 13:25.
La tanda de las 13:00 se conserva.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
IBIZA = "Ibiza Publicidad, S_A_"
MENORCA = "Menorca de Publicidad, S_A_"
BACKUP = Path(r"C:\Users\Andres\AppData\Local\Temp\mpc26-01595-duplicados-borrados.json")

# Diciembre de las dos tandas ya está registrado en venta y en compra.
# Buena: EX26-M8409 / FC26-01200. Duplicada: EX26-M8410 / FC26-01201.
# Se borran solo los borradores que siguen abiertos.
SALES = [f"ML2698{n:02d}" for n in range(63, 74)]  # ML269863..ML269873 (11)
PURCH = [f"FBO26-{n:05d}" for n in range(1682, 1693)]  # FBO26-01682..01692 (11)


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name: str) -> str:
    return "[" + name.replace("]", "]]") + "]"


def colset(cur, table: str) -> list[str]:
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ?
        """,
        table,
    )
    return [r[0] for r in cur.fetchall()]


def table_exists(cur, table: str) -> bool:
    cur.execute("SELECT 1 FROM sys.tables WHERE name = ?", table)
    return cur.fetchone() is not None


def placeholders(n: int) -> str:
    return ",".join("?" for _ in range(n))


def fetch_dicts(cur, sql: str, params: tuple) -> list[dict]:
    cur.execute(sql, params)
    names = [d[0] for d in cur.description]
    out = []
    for row in cur.fetchall():
        item = {}
        for k, v in zip(names, row):
            if isinstance(v, datetime):
                item[k] = v.isoformat(sep=" ")
            elif isinstance(v, bytes):
                item[k] = v.hex()
            else:
                item[k] = v
        out.append(item)
    return out


def ext_tables(cur, company: str, base: str) -> list[str]:
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE ? ORDER BY name",
        f"{company}${base}${APP}$ext",
    )
    # también otras extensiones
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE ? ORDER BY name",
        f"{company}${base}$%$ext",
    )
    return [r[0] for r in cur.fetchall()]


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        raise SystemExit("ABORT: " + msg)


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
        autocommit=False,
    )
    cur = cn.cursor()

    cto = f"Nº Contrato${EXT}"
    proy = f"Nº Proyecto${EXT}"

    # --- Comprobaciones de los duplicados ---
    print("\n=== COMPROBACIONES DUPLICADOS ===")
    print("ventas", SALES[0], "..", SALES[-1], "n=", len(SALES))
    print("compras", PURCH[0], "..", PURCH[-1], "n=", len(PURCH))

    sh = f"{MALLA}$Sales Header${APP}"
    she = f"{MALLA}$Sales Header${APP}$ext"
    sl = f"{MALLA}$Sales Line${APP}"
    cto_s = f"Nº Contrato${EXT}"
    sales_rows = fetch_dicts(
        cur,
        f"""
        SELECT RTRIM(h.[No_]) AS DocNo, h.[Document Type] AS DocType,
               RTRIM(h.[Posting No_]) AS PostingNo, RTRIM(h.[Last Posting No_]) AS LastPostingNo,
               h.[$systemCreatedAt] AS CreatedAt, RTRIM(ISNULL(e.{br(cto_s)}, '')) AS Contrato,
               (SELECT COUNT(*) FROM {br(sl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]) AS Lineas
        FROM {br(sh)} h
        LEFT JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_]) IN ({placeholders(len(SALES))})
        ORDER BY h.[No_]
        """,
        tuple(SALES),
    )
    assert_true(len(sales_rows) == 11, f"facturas venta encontradas {len(sales_rows)} != 11")
    for r in sales_rows:
        assert_true((r["PostingNo"] or "") == "" and (r["LastPostingNo"] or "") == "", f"{r['DocNo']} tiene nº registro")
        assert_true(r["Contrato"] == "MPC26-01595", f"{r['DocNo']} contrato {r['Contrato']}")
        assert_true(str(r["CreatedAt"]).startswith("2026-12-11 13:25"), f"{r['DocNo']} creado {r['CreatedAt']}")
        assert_true(r["Lineas"] == 1, f"{r['DocNo']} lineas {r['Lineas']}")

    # la tanda buena sigue ahí
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(sh)} h
        JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(e.{br(cto_s)})='MPC26-01595'
          AND RTRIM(h.[No_]) BETWEEN 'ML269851' AND 'ML269861'
        """
    )
    assert_true(cur.fetchone()[0] == 11, "la tanda de las 13:00 (enero-noviembre) no está completa")

    ph = f"{IBIZA}$Purchase Header${APP}"
    phe = f"{IBIZA}$Purchase Header${APP}$ext"
    pl = f"{IBIZA}$Purchase Line${APP}"
    purch_rows = fetch_dicts(
        cur,
        f"""
        SELECT RTRIM(h.[No_]) AS DocNo, h.[Document Type] AS DocType,
               RTRIM(h.[Posting No_]) AS PostingNo, RTRIM(h.[Last Posting No_]) AS LastPostingNo,
               RTRIM(h.[Vendor Invoice No_]) AS VendInv,
               h.[$systemCreatedAt] AS CreatedAt,
               RTRIM(ISNULL(e.{br(cto_s)}, '')) AS Contrato,
               RTRIM(ISNULL(e.{br(proy)}, '')) AS Proyecto,
               (SELECT COUNT(*) FROM {br(pl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]) AS Lineas
        FROM {br(ph)} h
        LEFT JOIN {br(phe)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_]) IN ({placeholders(len(PURCH))})
        ORDER BY h.[No_]
        """,
        tuple(PURCH),
    )
    assert_true(len(purch_rows) == 11, f"facturas compra encontradas {len(purch_rows)} != 11")
    for r in purch_rows:
        assert_true((r["PostingNo"] or "") == "" and (r["LastPostingNo"] or "") == "", f"{r['DocNo']} compra registrada?")
        assert_true(r["Contrato"] == "IBC26-00454", f"{r['DocNo']} contrato {r['Contrato']}")
        assert_true(r["Proyecto"] == "PR26-I0556", f"{r['DocNo']} proyecto {r['Proyecto']}")
        assert_true(str(r["CreatedAt"]).startswith("2026-12-11 13:25"), f"{r['DocNo']} creado {r['CreatedAt']}")
        assert_true(r["Lineas"] == 1, f"{r['DocNo']} lineas {r['Lineas']}")
        print(" compra", r["DocNo"], "vendinv", r["VendInv"], "creada", r["CreatedAt"])

    # nº de factura de proveedor de la tanda duplicada no debe existir como factura registrada
    vend_invs = sorted({r["VendInv"] for r in purch_rows if r["VendInv"]})
    print("vendor invoice nos de la tanda duplicada (no se toca la factura registrada)", vend_invs)

    # cartera / aprobación: cualquier tabla con columna de borrador o approval que apunte a estos nº
    for company, docs in ((MALLA, SALES), (IBIZA, PURCH)):
        cur.execute(
            """
            SELECT t.name, c.name
            FROM sys.tables t
            JOIN sys.columns c ON c.object_id = t.object_id
            JOIN sys.types ty ON ty.user_type_id = c.user_type_id
            WHERE t.name LIKE ?
              AND ty.name IN ('nvarchar', 'varchar', 'nchar', 'char')
              AND (c.name LIKE '%Borrador%' OR t.name LIKE '%Approval Entry%'
                   OR t.name LIKE '%Document Attachment%' OR t.name LIKE '%Reservation Entry%')
            """,
            company + "$%",
        )
        hits = cur.fetchall()
        seen = set()
        for tname, col in hits:
            if (tname, col) in seen:
                continue
            seen.add((tname, col))
            cur.execute(
                f"SELECT COUNT(*) FROM {br(tname)} WHERE RTRIM(CAST({br(col)} AS nvarchar(40))) IN ({placeholders(len(docs))})",
                tuple(docs),
            )
            n = cur.fetchone()[0]
            assert_true(n == 0, f"{tname}.{col} tiene {n} filas ligadas")
            if n == 0:
                pass
        print(f"  revisadas {len(seen)} columnas de cartera/aprobación en {company}")

    # movimientos contables / comentarios
    for company, docs, tables in (
        (MALLA, SALES, ("Cust_ Ledger Entry", "G_L Entry", "VAT Entry", "Sales Comment Line")),
        (IBIZA, PURCH, ("Vendor Ledger Entry", "G_L Entry", "VAT Entry", "Purch_ Comment Line")),
    ):
        for tbl in tables:
            tname = f"{company}${tbl}${APP}"
            if not table_exists(cur, tname):
                print("  no existe", tname)
                continue
            cs = colset(cur, tname)
            col = "Document No_" if "Document No_" in cs else ("No_" if "No_" in cs else None)
            if not col:
                print("  sin col doc", tname)
                continue
            cur.execute(
                f"SELECT COUNT(*) FROM {br(tname)} WHERE RTRIM({br(col)}) IN ({placeholders(len(docs))})",
                tuple(docs),
            )
            n = cur.fetchone()[0]
            assert_true(n == 0, f"{tname} tiene {n} filas")
            print(f"  limpio {tname}")

    # backup
    backup = {"sales_headers": sales_rows, "purch_headers": purch_rows, "tables": {}}
    targets: list[tuple[str, str, str]] = []
    # (table, key column, kind)
    for t in ext_tables(cur, MALLA, "Sales Header"):
        targets.append((t, "No_", "sales"))
    for t in ext_tables(cur, MALLA, "Sales Line"):
        targets.append((t, "Document No_", "sales"))
    targets.append((f"{MALLA}$Sales Header${APP}", "No_", "sales"))
    targets.append((f"{MALLA}$Sales Line${APP}", "Document No_", "sales"))
    for t in ext_tables(cur, IBIZA, "Purchase Header"):
        targets.append((t, "No_", "purch"))
    for t in ext_tables(cur, IBIZA, "Purchase Line"):
        targets.append((t, "Document No_", "purch"))
    targets.append((f"{IBIZA}$Purchase Header${APP}", "No_", "purch"))
    targets.append((f"{IBIZA}$Purchase Line${APP}", "Document No_", "purch"))

    print("\nTablas a borrar:")
    for t, key, kind in targets:
        docs = SALES if kind == "sales" else PURCH
        cs = colset(cur, t)
        assert_true(key in cs, f"{t} sin {key}")
        extra = ""
        params: tuple = tuple(docs)
        if "Document Type" in cs:
            extra = " AND [Document Type]=2"
        cur.execute(
            f"SELECT COUNT(*) FROM {br(t)} WHERE RTRIM({br(key)}) IN ({placeholders(len(docs))}){extra}",
            params,
        )
        n = cur.fetchone()[0]
        print(f"  {n:3}  {t}")
        backup["tables"][t] = n
        expected = 11
        assert_true(n == expected, f"{t} tiene {n} filas, se esperaban {expected}")

    # volcado mínimo de líneas (importe y descripción) por si hay que rehacer
    backup["sales_lines"] = fetch_dicts(
        cur,
        f"""
        SELECT RTRIM([Document No_]) AS Doc, [Line No_] AS Ln, RTRIM([No_]) AS ItemNo,
               RTRIM([Description]) AS Descr, [Quantity] AS Qty, [Unit Price] AS Price,
               [Line Amount] AS Amt
        FROM {br(sl)}
        WHERE [Document Type]=2 AND RTRIM([Document No_]) IN ({placeholders(len(SALES))})
        """,
        tuple(SALES),
    )
    backup["purch_lines"] = fetch_dicts(
        cur,
        f"""
        SELECT RTRIM([Document No_]) AS Doc, [Line No_] AS Ln, RTRIM([No_]) AS ItemNo,
               RTRIM([Description]) AS Descr, [Quantity] AS Qty, [Direct Unit Cost] AS Cost,
               [Line Amount] AS Amt
        FROM {br(pl)}
        WHERE [Document Type]=2 AND RTRIM([Document No_]) IN ({placeholders(len(PURCH))})
        """,
        tuple(PURCH),
    )
    BACKUP.write_text(json.dumps(backup, ensure_ascii=False, default=str, indent=2), encoding="utf-8")
    print("backup", BACKUP)

    # borrado: líneas primero
    for t, key, kind in targets:
        if "Line" not in t.split("$")[1]:
            continue
        docs = SALES if kind == "sales" else PURCH
        cs = colset(cur, t)
        extra = " AND [Document Type]=2" if "Document Type" in cs else ""
        cur.execute(
            f"DELETE FROM {br(t)} WHERE RTRIM({br(key)}) IN ({placeholders(len(docs))}){extra}",
            tuple(docs),
        )
        print(f"DELETE lineas {cur.rowcount} {t}")

    for t, key, kind in targets:
        if "Line" in t.split("$")[1]:
            continue
        docs = SALES if kind == "sales" else PURCH
        cs = colset(cur, t)
        extra = " AND [Document Type]=2" if "Document Type" in cs else ""
        cur.execute(
            f"DELETE FROM {br(t)} WHERE RTRIM({br(key)}) IN ({placeholders(len(docs))}){extra}",
            tuple(docs),
        )
        print(f"DELETE cab {cur.rowcount} {t}")

    # verificación
    cur.execute(
        f"SELECT COUNT(*) FROM {br(sh)} WHERE [Document Type]=2 AND RTRIM([No_]) IN ({placeholders(len(SALES))})",
        tuple(SALES),
    )
    left_s = cur.fetchone()[0]
    cur.execute(
        f"SELECT COUNT(*) FROM {br(ph)} WHERE [Document Type]=2 AND RTRIM([No_]) IN ({placeholders(len(PURCH))})",
        tuple(PURCH),
    )
    left_p = cur.fetchone()[0]
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(sh)} h
        JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(e.{br(cto_s)})='MPC26-01595'
        """
    )
    keep_s = cur.fetchone()[0]
    cur.execute(
        f"""
        SELECT COUNT(*), SUM(CAST(l.[Line Amount] AS decimal(18,2)))
        FROM {br(ph)} h
        JOIN {br(pl)} l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_]) BETWEEN 'FBO26-01670' AND 'FBO26-01680'
        """
    )
    keep_p, sum_p = cur.fetchone()
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(ph)}
        WHERE [Document Type]=2 AND RTRIM([No_])='FBO26-01669'
        """
    )
    keep_dic = cur.fetchone()[0]
    print(f"quedan duplicados venta={left_s} compra={left_p}")
    print(f"borradores venta que se conservan del contrato={keep_s}")
    print(f"compras enero-nov que se conservan={keep_p} importe={sum_p}; diciembre FBO26-01669 abierto={keep_dic}")
    assert_true(left_s == 0 and left_p == 0, "siguen quedando duplicados")
    assert_true(keep_s == 11, f"ventas borrador conservadas {keep_s}")
    assert_true(keep_p == 11 and float(sum_p) == 6435.0, f"compras conservadas {keep_p} {sum_p}")

    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise
