# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
PROY = "PR26-I0398"
MALLA = "PR26-M1395"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"


def main() -> None:
    e = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            e[k.strip()] = v.strip()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()
    t = f"Ibiza Publicidad, S_A_$Sales Invoice Line${APP}"
    cur.execute(
        "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
        "WHERE t.name=? AND c.name LIKE '%Job%'",
        t,
    )
    print("ibiza sil job cols", cur.fetchall())
    for col in ("Job No.", "Job No_", "Job Task No."):
        try:
            cur.execute(f"SELECT COUNT(*) FROM [{t}] WHERE [{col}] = ?", PROY)
            print(f"  {col} count", cur.fetchone()[0])
        except pyodbc.Error as ex:
            print(f"  {col} err", ex.args[0][:60])

    cur.execute(f"SELECT COUNT(*) FROM [{t}] WHERE [Description] LIKE ?", f"%{PROY}%")
    print("desc like", cur.fetchone()[0])

    jpl = f"Ibiza Publicidad, S_A_$Job Planning Line${APP}"
    cur.execute(
        """
        SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id
        WHERE t.name=? AND (c.name LIKE '%Invoice%' OR c.name LIKE '%Price%')
        ORDER BY c.column_id
        """,
        jpl,
    )
    inv_cols = [r[0] for r in cur.fetchall()]
    print("JPL invoice cols sample:", inv_cols[:20])

    select = ["[Line No_]", "[Type]", "[No_]", "[Description]"]
    for c in inv_cols:
        if c not in ("Line No_", "Type", "No_", "Description"):
            select.append(f"[{c}]")
    sel = ", ".join(select[:25])
    cur.execute(f"SELECT {sel} FROM [{jpl}] WHERE [Job No_] = ? ORDER BY [Line No_]", PROY)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print(f"JPL rows {len(rows)}")
    billing = [r for r in rows if r[cols.index("Type")] == 2]
    print(f"  billing type=2: {len(billing)}")
    for r in billing[:15]:
        d = dict(zip(cols, r))
        show = {k: d[k] for k in cols if d.get(k) not in (None, "", 0, 0.0) and k in cols}
        print("   ", {k: show[k] for k in list(show)[:12]})

    print("\nSearch HIT Ibiza sales tables")
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE 'Ibiza%Sales%'"
    )
    for (tn,) in cur.fetchall():
        cur.execute(
            "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
            "WHERE t.name=? AND c.system_type_id IN (167,231,175)",
            tn,
        )
        for (c,) in cur.fetchall()[:15]:
            try:
                cur.execute(f"SELECT COUNT(*) FROM [{tn}] WHERE [{c}] = ?", PROY)
                n = cur.fetchone()[0]
                if n:
                    print(" HIT", tn, c, n)
                    cur.execute(
                        f"SELECT TOP 5 [{c}] FROM [{tn}] WHERE [{c}] = ?",
                        PROY,
                    )
                    print("   ", cur.fetchall())
            except pyodbc.Error:
                pass

    print("\nSearch Malla sales / job ledger")
    for pat in ("Malla Publicidad$Sales%", "Malla Publicidad$Job Ledger Entry%"):
        cur.execute("SELECT name FROM sys.tables WHERE name LIKE ?", pat)
        for (tn,) in cur.fetchall():
            cur.execute(
                "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
                "WHERE t.name=? AND c.name IN ('Job No.','Job No_','Document No.','No_','Description')",
                tn,
            )
            colmap = {r[0] for r in cur.fetchall()}
            job_col = "Job No." if "Job No." in colmap else ("Job No_" if "Job No_" in colmap else None)
            if job_col:
                for proy in (PROY, MALLA):
                    try:
                        cur.execute(
                            f"SELECT COUNT(*) FROM [{tn}] WHERE [{job_col}] = ?",
                            proy,
                        )
                        n = cur.fetchone()[0]
                        if n:
                            print(f" HIT {tn} {job_col}={proy} -> {n}")
                    except pyodbc.Error:
                        pass

    jle = f"Ibiza Publicidad, S_A_$Job Ledger Entry${APP}"
    cur.execute(
        f"""
        SELECT [Entry No_], [Posting Date], [Document No_], [Type], [Job No_],
               [Total Cost (LCY)], [Total Price (LCY)], [Description], [No_]
        FROM [{jle}]
        WHERE [Job No_] = ?
        ORDER BY [Posting Date], [Entry No_]
        """,
        PROY,
    )
    jle_rows = cur.fetchall()
    print(f"\nJob Ledger Ibiza {len(jle_rows)} entries")
    sales_types = [r for r in jle_rows if r[3] in (3, 4, 5)]  # common sale-related
    print("  all types:", sorted({r[3] for r in jle_rows}))
    for r in jle_rows:
        if r[6] and float(r[6]) != 0:
            print("  price row:", r)

    gle = f"Ibiza Publicidad, S_A_$G_L Entry${APP}"
    cur.execute(
        f"""
        SELECT DISTINCT [Document No_], [Document Type], [Posting Date]
        FROM [{gle}]
        WHERE [Job No_] = ? AND [G_L Account No_] LIKE '7%'
        ORDER BY [Posting Date], [Document No_]
        """,
        PROY,
    )
    print("GL income docs for job:", cur.fetchall())

    malle_gle = f"Malla Publicidad$G_L Entry${APP}"
    for proy in (MALLA, PROY):
        cur.execute(
            f"""
            SELECT DISTINCT [Document No_], [Posting Date], SUM([Amount]) 
            FROM [{malle_gle}]
            WHERE [Job No_] = ? AND [G_L Account No_] LIKE '7%'
            GROUP BY [Document No_], [Posting Date]
            ORDER BY [Posting Date]
            """,
            proy,
        )
        rows = cur.fetchall()
        if rows:
            print(f"Malla GL income {proy}:", rows)

    # Factura venta vía número documento en job ledger
    docs = sorted({r[2] for r in jle_rows if r[2]})
    print("\nDocs from job ledger:", docs[:20])
    sih = f"Ibiza Publicidad, S_A_$Sales Invoice Header${APP}"
    sil = f"Ibiza Publicidad, S_A_$Sales Invoice Line${APP}"
    for doc in docs:
        if not doc:
            continue
        try:
            cur.execute(f"SELECT COUNT(*) FROM [{sil}] WHERE [Document No_] = ?", doc)
            n = cur.fetchone()[0]
            if n:
                cur.execute(
                    f"""
                    SELECT h.[No_], h.[Posting Date], h.[Sell-to Customer No_],
                           l.[Line No_], l.[No_], l.[Description], l.[Amount]
                    FROM [{sih}] h
                    JOIN [{sil}] l ON l.[Document No_] = h.[No_]
                    WHERE h.[No_] = ?
                    ORDER BY l.[Line No_]
                    """,
                    doc,
                )
                lines = cur.fetchall()
                print(f" Sales Inv {doc}: {len(lines)} lines")
                for ln in lines[:5]:
                    print("   ", ln)
                cur.execute(
                    f"""
                    SELECT [Global Dimension 2 Code], COUNT(*), SUM([Amount])
                    FROM [{gle}]
                    WHERE [Document No_] = ? AND [G_L Account No_] LIKE '7%'
                    GROUP BY [Global Dimension 2 Code]
                    """,
                    doc,
                )
                print("   dim2 reparto:", cur.fetchall()[:20])
        except pyodbc.Error:
            pass

    cn.close()


if __name__ == "__main__":
    main()