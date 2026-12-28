# -*- coding: utf-8 -*-
"""Investigación PR26-I0398 — solo lectura."""
from pathlib import Path
import pyodbc

ENV_PATH = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
PROY = "PR26-I0398"
BC_APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
MALLA_EXT = "7a7d3479-e693-4f3d-8336-aac424523182"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name: str) -> str:
    return f"[{name}]"


def main() -> None:
    env = load_env(ENV_PATH)
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
        f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};"
        "TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()

    print("=== TABLAS Job con PR26-I0398 ===")
    cur.execute(
        """
        SELECT t.name
        FROM sys.tables t
        WHERE t.name LIKE '%$Job$' + ?
        """,
        BC_APP,
    )
    job_tables = [r[0] for r in cur.fetchall()]
    for tname in sorted(job_tables):
        company = tname.split("$Job$")[0]
        try:
            cur.execute(
                f"SELECT TOP 3 {br('No_')}, {br('Description')} "
                f"FROM [{tname}] WHERE {br('No_')} = ?",
                PROY,
            )
            for row in cur.fetchall():
                print(f"  {company}: {row[0]} — {row[1] or ''}")
        except pyodbc.Error:
            pass

    print("\n=== Mapa Malla / Ibiza (Job ext Proyecto en empresa Origen) ===")
    malla_job_ext = f"Malla Publicidad$Job${MALLA_EXT}$ext"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND c.name LIKE '%Origen%'
        """,
        malla_job_ext,
    )
    orig_cols = [r[0] for r in cur.fetchall()]
    for c in orig_cols:
        cur.execute(
            f"SELECT {br('No_')}, {br(c)} FROM [{malla_job_ext}] WHERE {br(c)} = ?",
            PROY,
        )
        for row in cur.fetchall():
            print(f"  Malla proyecto {row[0]} <- origen Ibiza {row[1]}")

    # Proyecto en empresa Origen en cabecera Job Ibiza -> espejo Malla
    ibiza_job_ext_name = f"Ibiza Publicidad, S_A_$Job${MALLA_EXT}$ext"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND (c.name LIKE '%Origen%' OR c.name LIKE '%Empresa%')
        """,
        ibiza_job_ext_name,
    )
    for c in [r[0] for r in cur.fetchall()]:
        cur.execute(
            f"SELECT {br('No_')}, {br(c)} FROM [{ibiza_job_ext_name}] WHERE {br('No_')} = ?",
            PROY,
        )
        for row in cur.fetchall():
            print(f"  Ibiza Job ext {c}: {row}")

    cur.execute(
        f"SELECT {br('No_')}, {br('Description')} "
        f"FROM [Malla Publicidad$Job${BC_APP}] WHERE {br('No_')} LIKE ?",
        "PR26-I0398%",
    )
    for row in cur.fetchall():
        print(f"  Malla like: {row}")

    ibiza_job_ext = f"Ibiza Publicidad, S_A_$Job${MALLA_EXT}$ext"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name LIKE 'Ibiza%Job%' + ? AND c.name LIKE '%Origen%'
        """,
        MALLA_EXT,
    )
    for c in [r[0] for r in cur.fetchall()]:
        print("  col ibiza job ext:", c)

    print("\n=== Pedidos compra (Malla) con Nº Proyecto o línea Job ===")
    ph = f"Malla Publicidad$Purchase Header${BC_APP}"
    pl = f"Malla Publicidad$Purchase Line${BC_APP}"
    ple = f"Malla Publicidad$Purchase Line${MALLA_EXT}$ext"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND c.name LIKE '%Proyecto%'
        """,
        f"Malla Publicidad$Purchase Header${MALLA_EXT}$ext",
    )
    hdr_proy_cols = [r[0] for r in cur.fetchall()]
    c_hdr = hdr_proy_cols[0] if hdr_proy_cols else None
    if c_hdr:
        cur.execute(
            f"""
            SELECT h.{br('No_')}, h.{br('Document Type')}, h.{br('Buy-from Vendor No_')},
                   h.{br('Posting Description')}, he.{br(c_hdr)}
            FROM [{ph}] h
            LEFT JOIN [Malla Publicidad$Purchase Header${MALLA_EXT}$ext] he
              ON he.{br('Document Type')}=h.{br('Document Type')} AND he.{br('No_')}=h.{br('No_')}
            WHERE he.{br(c_hdr)} = ?
            ORDER BY h.{br('No_')}
            """,
            PROY,
        )
        for row in cur.fetchall():
            print("  PO hdr:", row)

    cur.execute(
        f"""
        SELECT h.{br('No_')}, l.{br('Line No_')}, l.{br('Job No_')}, l.{br('No_')}, l.{br('Description')}
        FROM [{ph}] h
        JOIN [{pl}] l ON l.{br('Document Type')}=h.{br('Document Type')} AND l.{br('Document No_')}=h.{br('No_')}
        WHERE l.{br('Job No_')} = ? OR h.{br('Posting Description')} LIKE ?
        ORDER BY h.{br('No_')}, l.{br('Line No_')}
        """,
        PROY,
        f"%{PROY}%",
    )
    po_lines = cur.fetchall()
    for row in po_lines:
        print("  PO line:", row)

    print("\n=== Pedidos compra Ibiza ===")
    iph = f"Ibiza Publicidad, S_A_$Purchase Header${BC_APP}"
    ipl = f"Ibiza Publicidad, S_A_$Purchase Line${BC_APP}"
    iphe = f"Ibiza Publicidad, S_A_$Purchase Header${MALLA_EXT}$ext"
    try:
        cur.execute(
            f"""
            SELECT h.{br('No_')}, h.{br('Document Type')}, h.{br('Buy-from Vendor No_')},
                   h.{br('Posting Description')}, l.{br('Line No_')}, l.{br('Job No_')}, l.{br('No_')},
                   l.{br('Description')}, l.{br('Quantity')}
            FROM [{iph}] h
            JOIN [{ipl}] l ON l.{br('Document Type')}=h.{br('Document Type')} AND l.{br('Document No_')}=h.{br('No_')}
            WHERE l.{br('Job No_')} = ?
            ORDER BY h.{br('No_')}, l.{br('Line No_')}
            """,
            PROY,
        )
        for row in cur.fetchall():
            print("  Ibiza PO:", row)
        cur.execute(
            """
            SELECT c.name FROM sys.columns c
            JOIN sys.tables t ON c.object_id = t.object_id
            WHERE t.name = ? AND c.name LIKE '%Proyecto%'
            """,
            iphe,
        )
        for c in [r[0] for r in cur.fetchall()]:
            cur.execute(
                f"""
                SELECT h.{br('No_')}, he.{br(c)}
                FROM [{iph}] h
                JOIN [{iphe}] he ON he.{br('Document Type')}=h.{br('Document Type')} AND he.{br('No_')}=h.{br('No_')}
                WHERE he.{br(c)} = ?
                """,
                PROY,
            )
            for row in cur.fetchall():
                print(f"  Ibiza PO hdr {c}:", row)
    except pyodbc.Error as ex:
        print("  (sin acceso tabla Ibiza PO)", ex.args[0][:80])

    print("\n=== Albaranes compra Ibiza (receipt) ===")
    iprh = f"Ibiza Publicidad, S_A_$Purch_ Rcpt_ Header${BC_APP}"
    iprl = f"Ibiza Publicidad, S_A_$Purch_ Rcpt_ Line${BC_APP}"
    iprle = f"Ibiza Publicidad, S_A_$Purch_ Rcpt_ Line${MALLA_EXT}$ext"
    try:
        cur.execute(
            f"""
            SELECT h.{br('No_')}, h.{br('Order No_')}, h.{br('Posting Date')}, h.{br('Buy-from Vendor No_')}
            FROM [{iprh}] h
            WHERE h.{br('Order No_')} = 'PC26-00279'
            ORDER BY h.{br('No_')}
            """
        )
        for rh in cur.fetchall():
            print("  Ibiza Rcpt hdr:", rh)
            cur.execute(
                f"""
                SELECT l.{br('Line No_')}, l.{br('No_')}, l.{br('Description')}, l.{br('Job No_')},
                       l.{br('Shortcut Dimension 2 Code')}, l.{br('Quantity')}
                FROM [{iprl}] l WHERE l.{br('Document No_')} = ?
                ORDER BY l.{br('Line No_')}
                """,
                rh[0],
            )
            for rl in cur.fetchall():
                print(f"      {rl}")
                # ext dimensions proyecto origen on receipt line
                cur.execute(
                    """
                    SELECT c.name FROM sys.columns c
                    JOIN sys.tables t ON c.object_id = t.object_id
                    WHERE t.name = ? AND c.name LIKE '%Proyecto%'
                    """,
                    iprle,
                )
                for c in [r[0] for r in cur.fetchall()]:
                    cur.execute(
                        f"SELECT {br(c)} FROM [{iprle}] WHERE {br('Document No_')}=? AND {br('Line No_')}=?",
                        rh[0],
                        rl[0],
                    )
                    for pr in cur.fetchall():
                        if pr[0]:
                            print(f"        ext {c}={pr[0]}")
    except pyodbc.Error as ex:
        print("  Ibiza rcpt err", str(ex)[:120])

    print("\n=== Líneas proyecto producción Ibiza + empresa recurso ===")
    ijpl = f"Ibiza Publicidad, S_A_$Job Planning Line${BC_APP}"
    ires = f"Ibiza Publicidad, S_A_$Resource${BC_APP}"
    irese = f"Ibiza Publicidad, S_A_$Resource${MALLA_EXT}$ext"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name LIKE 'Ibiza%Resource%' + ? AND (c.name LIKE '%Origen%' OR c.name LIKE '%Producci%')
        """,
        MALLA_EXT,
    )
    res_ext_cols = [r[0] for r in cur.fetchall()]
    emp_col = next((c for c in res_ext_cols if "Empresa" in c and "Origen" in c), None)
    prod_col = next((c for c in res_ext_cols if "Producci" in c), None)

    cur.execute(
        f"""
        SELECT jpl.{br('Line No_')}, jpl.{br('No_')}, jpl.{br('Description')},
               jpl.{br('Planning Date')}
        FROM [{ijpl}] jpl
        WHERE jpl.{br('Job No_')} = ? AND jpl.{br('Type')} = 1
        ORDER BY jpl.{br('Line No_')}
        """,
        PROY,
    )
    plan_lines = cur.fetchall()
    for row in plan_lines:
        res_no = row[1]
        extra = ""
        if emp_col and prod_col:
            cur.execute(
                f"""
                SELECT r.{br('Name')}, re.{br(emp_col)}, re.{br(prod_col)}
                FROM [{ires}] r
                LEFT JOIN [{irese}] re ON re.{br('No_')}=r.{br('No_')}
                WHERE r.{br('No_')} = ?
                """,
                res_no,
            )
            r2 = cur.fetchone()
            if r2:
                extra = f" | {r2[0]} empresa_orig={r2[1]} prod={r2[2]}"
        print(f"  plan {row}{extra}")

    print("\n=== Producciones relacionadas (Ibiza) ===")
    cur.execute(
        """
        SELECT t.name FROM sys.tables t
        WHERE t.name LIKE 'Ibiza%Producc%' OR t.name LIKE 'Malla Publicidad%Producc%'
        """
    )
    prod_tables = [r[0] for r in cur.fetchall()]
    for tname in prod_tables:
        if "$" not in tname:
            continue
        try:
            cur.execute(
                f"SELECT * FROM [{tname}] WHERE {br('Job No_')} = ? OR {br('Job No_ 2')} = ?",
                PROY,
                PROY,
            )
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            if rows:
                print(f"  Tabla {tname} ({len(rows)} filas), cols sample: {cols[:12]}")
                for row in rows[:30]:
                    d = dict(zip(cols, row))
                    keys = [
                        "Job No_",
                        "Line No_",
                        "No_",
                        "Job No.2",
                        "Line No.2",
                        "No.2",
                        "Description",
                        "Description 2",
                        "Empresa",
                    ]
                    show = {k: d.get(k) for k in keys if k in d and d.get(k) not in (None, "", 0)}
                    print(f"    {show}")
        except pyodbc.Error:
            pass

    print("\n=== Albaranes compra (receipt) Malla vinculados al proyecto ===")
    prh = f"Malla Publicidad$Purch_ Rcpt_ Header${BC_APP}"
    prl = f"Malla Publicidad$Purch_ Rcpt_ Line${BC_APP}"
    cur.execute(
        f"""
        SELECT h.{br('No_')}, h.{br('Order No_')}, h.{br('Posting Date')}, h.{br('Buy-from Vendor No_')}
        FROM [{prh}] h
        WHERE h.{br('Order No_')} IN (
            SELECT DISTINCT l.{br('Document No_')}
            FROM [{pl}] l
            WHERE l.{br('Job No_')} = ? AND l.{br('Document Type')} = 1
        )
        ORDER BY h.{br('No_')}
        """,
        PROY,
    )
    receipts = cur.fetchall()
    for rh in receipts:
        print("  Rcpt hdr:", rh)
        cur.execute(
            f"""
            SELECT {br('Line No_')}, {br('No_')}, {br('Description')}, {br('Job No_')},
                   {br('Shortcut Dimension 2 Code')}, {br('Quantity')}
            FROM [{prl}] WHERE {br('Document No_')} = ?
            ORDER BY {br('Line No_')}
            """,
            rh[0],
        )
        for rl in cur.fetchall():
            print(f"      line {rl}")

    # Receipt lines with job directly
    cur.execute(
        f"""
        SELECT h.{br('No_')}, l.{br('Line No_')}, l.{br('Job No_')}, l.{br('No_')}, l.{br('Shortcut Dimension 2 Code')}
        FROM [{prh}] h
        JOIN [{prl}] l ON l.{br('Document No_')}=h.{br('No_')}
        WHERE l.{br('Job No_')} = ?
        """,
        PROY,
    )
    for row in cur.fetchall():
        print("  Rcpt direct job:", row)

    print("\n=== Facturas compra Grepsa/Malla con proyecto origen I0398 ===")
    for co in ["Malla Publicidad", "Grepsa", "Ibiza Publicidad, S_A_"]:
        invh = f"{co}$Purch_ Inv_ Header${BC_APP}"
        invl = f"{co}$Purch_ Inv_ Line${BC_APP}"
        inve = f"{co}$Purch_ Inv_ Line${MALLA_EXT}$ext"
        try:
            cur.execute(
                f"""
                SELECT h.{br('No_')}, l.{br('Job No_')}, le.{br('Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182')}
                FROM [{invh}] h
                JOIN [{invl}] l ON l.{br('Document No_')}=h.{br('No_')}
                LEFT JOIN [{inve}] le ON le.{br('Document No_')}=l.{br('Document No_')} AND le.{br('Line No_')}=l.{br('Line No_')}
                WHERE l.{br('Job No_')} = ? OR le.{br('Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182')} = ?
                """,
                PROY,
                PROY,
            )
            for row in cur.fetchall():
                print(f"  {co} inv:", row)
        except pyodbc.Error:
            pass

    print("\n=== Extra: vendor 821, recurso producción, dim 15 ===")
    for co in ["Ibiza Publicidad, S_A_", "Malla Publicidad"]:
        vtbl = f"{co}$Vendor${BC_APP}"
        cur.execute(
            f"SELECT {br('No_')}, {br('Name')} FROM [{vtbl}] WHERE {br('No_')} IN ('821','71')"
        )
        for r in cur.fetchall():
            print(f"  Vendor {co}: {r}")
        rtbl = f"{co}$Resource${BC_APP}"
        rtble = f"{co}$Resource${MALLA_EXT}$ext"
        try:
            cur.execute(
                f"""
                SELECT r.{br('No_')}, r.{br('Name')}
                FROM [{rtbl}] r WHERE r.{br('No_')} = '111080000023' OR r.{br('No_')} = '15'
                """
            )
            for r in cur.fetchall():
                print(f"  Resource {co}: {r}")
            cur.execute(
                """
                SELECT c.name FROM sys.columns c
                JOIN sys.tables t ON c.object_id=t.object_id
                WHERE t.name = ? AND (c.name LIKE '%Origen%' OR c.name LIKE '%Producci%')
                """,
                rtble,
            )
            cols = [x[0] for x in cur.fetchall()]
            emp = next((c for c in cols if "Empresa" in c), None)
            prod = next((c for c in cols if "Producci" in c), None)
            if emp:
                cur.execute(
                    f"SELECT r.{br('No_')}, re.{br(emp)}, {br(prod) if prod else emp} "
                    f"FROM [{rtbl}] r LEFT JOIN [{rtble}] re ON re.{br('No_')}=r.{br('No_')} "
                    f"WHERE r.{br('No_')} IN ('111080000023','15')"
                )
                for r in cur.fetchall():
                    print(f"  Resource ext {co}: {r}")
        except pyodbc.Error as ex:
            print(f"  res err {co}: {ex.args[0][:60]}")

    dvt = f"Ibiza Publicidad, S_A_$Dimension Value${BC_APP}"
    cur.execute(
        f"SELECT {br('Code')}, {br('Name')} FROM [{dvt}] WHERE {br('Code')} = '15' AND {br('Dimension Code')} LIKE '%2%'"
    )
    for r in cur.fetchall():
        print("  Dim value:", r)

    print("\n=== Job planning lines (todos los tipos) Ibiza ===")
    cur.execute(
        f"""
        SELECT {br('Line No_')}, {br('Type')}, {br('No_')}, {br('Description')}, {br('Planning Date')}
        FROM [{ijpl}] WHERE {br('Job No_')} = ? ORDER BY {br('Line No_')}
        """,
        PROY,
    )
    for r in cur.fetchall():
        print("  JPL:", r)

    print("\n=== Calculo Albaranes Ibiza (albarán ALCO26-0769) ===")
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE 'Ibiza%Calculo%Albaran%'"
    )
    for tname in [x[0] for x in cur.fetchall()]:
        cur.execute(f"SELECT TOP 5 * FROM [{tname}]")
        cols = [d[0] for d in cur.description]
        print("  table", tname, "cols", cols[:15])
        # find rows for receipt
        for c in cols:
            if "Document" in c or "Albar" in c or "Rcpt" in c:
                try:
                    cur.execute(
                        f"SELECT COUNT(*) FROM [{tname}] WHERE [{c}] = 'ALCO26-0769'"
                    )
                    n = cur.fetchone()[0]
                    if n:
                        print(f"    {c}={n} rows")
                        cur.execute(f"SELECT TOP 20 * FROM [{tname}] WHERE [{c}]='ALCO26-0769'")
                        for row in cur.fetchall():
                            print("     ", dict(zip(cols, row)))
                except pyodbc.Error:
                    pass

    print("\n=== Pedido venta Malla ref Ibiza / PC26-00279 ===")
    for co in ["Malla Publicidad", "Grepsa"]:
        sh = f"{co}$Sales Header${BC_APP}"
        sle = f"{co}$Sales Line${BC_APP}"
        try:
            cur.execute(
                f"""
                SELECT h.{br('No_')}, h.{br('Document Type')}, l.{br('Line No_')}, l.{br('Job No_')},
                       l.{br('No_')}, l.{br('Description')}
                FROM [{sh}] h
                JOIN [{sle}] l ON l.{br('Document Type')}=h.{br('Document Type')} AND l.{br('Document No_')}=h.{br('No_')}
                WHERE h.{br('External Document No_')} = 'PC26-00279' OR l.{br('Description')} LIKE '%I0398%'
                   OR l.{br('Job No_')} LIKE '%I0398%'
                """
            )
            for r in cur.fetchall():
                print(f"  {co} sales:", r)
            ph2 = f"{co}$Purchase Header${BC_APP}"
            pl2 = f"{co}$Purchase Line${BC_APP}"
            cur.execute(
                f"""
                SELECT h.{br('No_')}, h.{br('Posting Description')}, l.{br('Job No_')}, l.{br('No_')}
                FROM [{ph2}] h
                JOIN [{pl2}] l ON l.{br('Document Type')}=h.{br('Document Type')} AND l.{br('Document No_')}=h.{br('No_')}
                WHERE h.{br('Vendor Order No_')} = 'PC26-00279' OR h.{br('Posting Description')} LIKE '%I0398%'
                """
            )
            for r in cur.fetchall():
                print(f"  {co} PO:", r)
        except pyodbc.Error:
            pass

    print("\n=== Produccines Relacionadas (buscar tabla) ===")
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE '%Produccin%Relacionad%'"
    )
    for tname in [x[0] for x in cur.fetchall()]:
        print("  tbl", tname)
        cur.execute(
            f"SELECT COUNT(*) FROM [{tname}] WHERE {br('Job No_')} = ?",
            PROY,
        )
        n = cur.fetchone()[0]
        print(f"    rows job={n}")
        if n:
            cur.execute(f"SELECT TOP 30 * FROM [{tname}] WHERE {br('Job No_')} = ?", PROY)
            cols = [d[0] for d in cur.description]
            for row in cur.fetchall():
                show = {k: dict(zip(cols, row)).get(k) for k in cols if k in (
                    "Job No_", "Line No_", "No_", "Job No_ 2", "Line No_ 2", "No_ 2",
                    "Description", "Description 2", "Empresa"
                )}
                print("    ", {k: v for k, v in show.items() if v not in (None, "", 0)})

    print("\n=== Produccines Relacionadas COMPLETAS (Ibiza) ===")
    rel = f"Ibiza Publicidad, S_A_$Produccines Relacionadas${MALLA_EXT}"
    cur.execute(f"SELECT * FROM [{rel}] WHERE {br('Job No_')} = ? ORDER BY {br('Line No_ 2')}", PROY)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print(f"  total filas: {len(rows)}")
    for row in rows:
        d = dict(zip(cols, row))
        print(
            f"  prod L{d.get('Line No_')} {d.get('No_')} -> reserva {d.get('No_ 2')} "
            f"proy2={d.get('Job No_ 2')} lin2={d.get('Line No_ 2')} emp={d.get('Empresa')} "
            f"desc2={d.get('Description 2')}"
        )

    print("\n=== Soportes proyecto sin relación producción (línea 50000) ===")
    cur.execute(
        f"""
        SELECT jpl.{br('Line No_')}, jpl.{br('No_')}, jpl.{br('Description')}
        FROM [{ijpl}] jpl
        WHERE jpl.{br('Job No_')} = ? AND jpl.{br('Line No_')} >= 60000
        ORDER BY jpl.{br('Line No_')}
        """,
        PROY,
    )
    all_sop = {r[1]: r for r in cur.fetchall()}
    linked = {d.get("No_ 2") or d.get("Description 2") for d in (dict(zip(cols, row)) for row in rows)}
    # match by description 2 or resource no
    linked_nos = set()
    for row in rows:
        d = dict(zip(cols, row))
        if d.get("No_ 2"):
            linked_nos.add(str(d.get("No_ 2")).strip())
        if d.get("Description 2"):
            for k, v in all_sop.items():
                if v[2] == d.get("Description 2"):
                    linked_nos.add(k)
    missing = [v for k, v in all_sop.items() if k not in linked_nos and v[2] not in linked]
    print(f"  soportes en proyecto: {len(all_sop)}, con relación: {len(linked_nos)}, sin relación: {len(missing)}")
    for m in missing:
        print(f"    SIN REL: {m}")

    print("\n=== Asientos contabilidad albarán ALCO26-0769 (Ibiza) ===")
    gle = f"Ibiza Publicidad, S_A_$G_L Entry${BC_APP}"
    cur.execute(
        f"""
        SELECT {br('Entry No_')}, {br('Document No_')}, {br('G_L Account No_')},
               {br('Global Dimension 2 Code')}, {br('Global Dimension 3 Code')},
               {br('Amount')}, {br('Description')}
        FROM [{gle}]
        WHERE {br('Document No_')} = 'ALCO26-0769'
        ORDER BY {br('Entry No_')}
        """
    )
    refs = set()
    for r in cur.fetchall():
        refs.add(r[3])
        print("  GL:", r)

    print("\n=== Recursos dim2 en asientos (¿son de Ibiza?) ===")
    for code in sorted(refs):
        if not code:
            continue
        cur.execute(
            f"SELECT {br('No_')}, {br('Name')} FROM [{ires}] WHERE {br('No_')} = ?",
            code,
        )
        r = cur.fetchone()
        if r:
            print(f"  dim2/recurso {code}: Ibiza {r}")
        else:
            # maybe dimension is not resource no
            cur.execute(
                f"SELECT {br('Code')}, {br('Name')}, {br('Dimension Code')} FROM [{dvt}] WHERE {br('Code')} = ?",
                code,
            )
            r2 = cur.fetchone()
            print(f"  dim2 {code}: value {r2}")

    cn.close()


if __name__ == "__main__":
    main()