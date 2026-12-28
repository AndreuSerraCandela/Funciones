# -*- coding: utf-8 -*-
"""Detalle lineas y compras espejo. Solo lectura."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"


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
        WHERE t.name = ? ORDER BY c.column_id
        """,
        table,
    )
    return [r[0] for r in cur.fetchall()]


def companies(cur, suffix: str) -> list[str]:
    cur.execute("SELECT t.name FROM sys.tables t WHERE t.name LIKE ?", f"%${suffix}${APP}")
    out = []
    needle = f"${suffix}${APP}"
    for (name,) in cur.fetchall():
        if name.endswith(needle):
            out.append(name[: -len(needle)])
    return sorted(out)


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=180,
    )
    cur = cn.cursor()

    malla = "Malla Publicidad"
    line = f"{malla}$Sales Line${APP}"
    linex = f"{malla}$Sales Line${APP}$ext"
    hdr = f"{malla}$Sales Header${APP}"
    lc = colset(cur, line)
    lx = colset(cur, linex)
    hc = colset(cur, hdr)
    print("HDR cols interes:", [c for c in hc if any(k in c.lower() for k in ("creat", "user", "time", "series", "no_ series", "posting", "due", "order"))])
    print("LINE ext interes:", [c for c in lx if "5010" in c or "Intercompany" in c or "Empresa Compra" in c or "Contrato Origen" in c or "Linea Origen" in c])

    doc_ic = next((c for c in lx if c.startswith("Doc Intercompany Compra")), None)
    emp_c = next((c for c in lx if c.startswith("Empresa Compra$")), None)
    desc = "Description" if "Description" in lc else None

    extra = ""
    if doc_ic:
        extra += f", RTRIM(ISNULL(x.{br(doc_ic)}, ''))"
    if emp_c:
        extra += f", RTRIM(ISNULL(x.{br(emp_c)}, ''))"

    print("\n=== LINEAS BORRADORES MPC26-01595 ===")
    cur.execute(
        f"""
        SELECT RTRIM(l.[Document No_]), l.[Line No_], l.[Type], RTRIM(l.[No_]),
               RTRIM(l.[Description]), l.[Quantity], l.[Unit Price], l.[Line Amount]
               {extra}
        FROM {br(line)} l
        LEFT JOIN {br(linex)} x
          ON x.[Document Type]=l.[Document Type] AND x.[Document No_]=l.[Document No_]
         AND x.[Line No_]=l.[Line No_]
        WHERE l.[Document Type]=2 AND l.[Document No_] BETWEEN 'ML269850' AND 'ML269873'
        ORDER BY l.[Document No_], l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # timestamps si existen
    created = [c for c in hc if "systemCreated" in c or c.endswith("Created At") or "timestamp" == c.lower()]
    print("\ncreated-like", created[:20])

    # serie y order no
    print("\n=== CABECERAS claves ===")
    want = [c for c in hc if c in (
        "No_", "Posting Date", "Document Date", "Due Date", "Order Date",
        "No_ Series", "Posting No_ Series", "Posting No_", "Your Reference",
        "External Document No_", "User ID", "Assigned User ID", "Quote No_",
        "Prepayment No_ Series", "Reason Code",
    ) or c.startswith("No_ Series")]
    # User ID a veces no está en header
    sel = ", ".join(f"RTRIM(CAST(h.{br(c)} AS nvarchar(80)))" for c in ("No_", "Posting Date", "Due Date", "No_ Series", "Posting No_ Series", "Your Reference", "External Document No_", "Sell-to Customer No_", "$systemCreatedAt", "$systemCreatedBy") if c in hc)
    cur.execute(
        f"""
        SELECT {sel}
        FROM {br(hdr)} h
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'ML269850' AND 'ML269873'
        ORDER BY h.[No_]
        """
    )
    print(sel)
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # compras por nº factura venta o proyecto
    print("\n=== COMPRAS Ibiza por Vendor Invoice No / Your Reference / proyecto ===")
    ibiza = "Ibiza Publicidad, S_A_"
    ph = f"{ibiza}$Purchase Header${APP}"
    px = f"{ibiza}$Purchase Header${APP}$ext"
    pl = f"{ibiza}$Purchase Line${APP}"
    pc = colset(cur, ph)
    pec = colset(cur, px)
    proy = next((c for c in pec if c.startswith("Nº Proyecto$")), None)
    cto = next((c for c in pec if c.startswith("Nº Contrato$") and "Venta" not in c), None)
    ctov = next((c for c in pec if c.startswith("Nº Contrato Venta")), None)
    print("proy", proy, "cto", cto, "ctov", ctov)
    vendor_inv = "Vendor Invoice No_" if "Vendor Invoice No_" in pc else None
    your = "Your Reference" if "Your Reference" in pc else None

    where_parts = []
    params = []
    if vendor_inv:
        where_parts.append(f"RTRIM(h.{br(vendor_inv)}) BETWEEN 'ML269850' AND 'ML269873'")
    if your:
        where_parts.append(f"RTRIM(h.{br(your)}) BETWEEN 'ML269850' AND 'ML269873'")
    if proy:
        where_parts.append(f"RTRIM(ISNULL(e.{br(proy)}, '')) = 'PR26-M2174'")
    if cto:
        where_parts.append(f"RTRIM(ISNULL(e.{br(cto)}, '')) = 'MPC26-01595'")
    if where_parts:
        cur.execute(
            f"""
            SELECT h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Buy-from Vendor No_]),
                   RTRIM(h.[Buy-from Vendor Name]), h.[Posting Date],
                   RTRIM(ISNULL(h.{br(vendor_inv)}, '')),
                   {('RTRIM(ISNULL(e.' + br(proy) + ', \'\'))' if proy else "''")}
            FROM {br(ph)} h
            LEFT JOIN {br(px)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
            WHERE {" OR ".join(where_parts)}
            """
        )
        rows = cur.fetchall()
        print(f"cabeceras compra abiertas Ibiza: {len(rows)}")
        for r in rows:
            print("|".join("" if v is None else str(v).strip() for v in r))

    # registradas
    for tbl in ("Purch_ Inv_ Header", "Purch_ Cr_ Memo Hdr_"):
        h = f"{ibiza}${tbl}${APP}"
        x = f"{ibiza}${tbl}${APP}$ext"
        if not colset(cur, h):
            continue
        hc2 = colset(cur, h)
        xc2 = colset(cur, x)
        proy2 = next((c for c in xc2 if c.startswith("Nº Proyecto$")), None)
        vinv = "Vendor Invoice No_" if "Vendor Invoice No_" in hc2 else None
        parts = []
        if vinv:
            parts.append(f"RTRIM(h.{br(vinv)}) BETWEEN 'ML269850' AND 'ML269873'")
        if proy2:
            parts.append(f"RTRIM(ISNULL(e.{br(proy2)}, '')) = 'PR26-M2174'")
        if not parts:
            continue
        cur.execute(
            f"""
            SELECT '{tbl}', RTRIM(h.[No_]), h.[Posting Date],
                   RTRIM(h.[Buy-from Vendor Name]),
                   {('RTRIM(h.' + br(vinv) + ')' if vinv else "''")},
                   {('RTRIM(ISNULL(e.' + br(proy2) + ', \'\'))' if proy2 else "''")}
            FROM {br(h)} h
            LEFT JOIN {br(x)} e ON e.[No_]=h.[No_]
            WHERE {" OR ".join(parts)}
            """
        )
        rows = cur.fetchall()
        print(f"{tbl} Ibiza: {len(rows)}")
        for r in rows:
            print("|".join("" if v is None else str(v).strip() for v in r))

    # cualquier empresa: vendor invoice no en el rango o proyecto PR26-M2174
    print("\n=== BUSQUEDA GLOBAL vendor invoice ML26985x / proyecto PR26-M2174 ===")
    for co in companies(cur, "Purchase Header"):
        h = f"{co}$Purchase Header${APP}"
        x = f"{co}$Purchase Header${APP}$ext"
        hc2 = colset(cur, h)
        xc2 = colset(cur, x)
        vinv = "Vendor Invoice No_" if "Vendor Invoice No_" in hc2 else None
        proy2 = next((c for c in xc2 if c.startswith("Nº Proyecto$")), None)
        parts = []
        if vinv:
            parts.append(f"RTRIM(h.{br(vinv)}) LIKE 'ML2698%'")
        if proy2:
            parts.append(f"RTRIM(ISNULL(e.{br(proy2)}, '')) IN ('PR26-M2174')")
        if not parts:
            continue
        cur.execute(
            f"""
            SELECT COUNT(*)
            FROM {br(h)} h
            LEFT JOIN {br(x)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
            WHERE {" OR ".join(parts)}
            """
        )
        n = cur.fetchone()[0]
        if n:
            print(f"  {co}: {n}")

    for co in companies(cur, "Purch_ Inv_ Header"):
        h = f"{co}$Purch_ Inv_ Header${APP}"
        x = f"{co}$Purch_ Inv_ Header${APP}$ext"
        hc2 = colset(cur, h)
        xc2 = colset(cur, x)
        vinv = "Vendor Invoice No_" if "Vendor Invoice No_" in hc2 else None
        proy2 = next((c for c in xc2 if c.startswith("Nº Proyecto$")), None)
        parts = []
        if vinv:
            parts.append(f"RTRIM(h.{br(vinv)}) LIKE 'ML2698%'")
        if proy2:
            parts.append(f"RTRIM(ISNULL(e.{br(proy2)}, '')) = 'PR26-M2174'")
        if not parts:
            continue
        cur.execute(
            f"""
            SELECT COUNT(*) FROM {br(h)} h
            LEFT JOIN {br(x)} e ON e.[No_]=h.[No_]
            WHERE {" OR ".join(parts)}
            """
        )
        n = cur.fetchone()[0]
        if n:
            print(f"  PIH {co}: {n}")

    print("\n=== MHC26-00384 LINEAS PEDIDO Y FACTURA Menorca ===")
    menorca = "Menorca de Publicidad, S_A_"
    sl = f"{menorca}$Sales Line${APP}"
    sil = f"{menorca}$Sales Invoice Line${APP}"
    cur.execute(
        f"""
        SELECT 'PEDIDO', l.[Line No_], l.[Type], RTRIM(l.[No_]), RTRIM(l.[Description]),
               l.[Quantity], l.[Unit Price], l.[Line Amount], l.[Amount]
        FROM {br(sl)} l
        WHERE l.[Document Type]=1 AND RTRIM(l.[Document No_])='MHC26-00384'
        ORDER BY l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))
    cur.execute(
        f"""
        SELECT 'FRA', l.[Line No_], l.[Type], RTRIM(l.[No_]), RTRIM(l.[Description]),
               l.[Quantity], l.[Unit Price], l.[Line Amount], l.[Amount]
        FROM {br(sil)} l
        WHERE RTRIM(l.[Document No_])='EX26-H1047'
        ORDER BY l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # cabecera factura registrada
    sih = f"{menorca}$Sales Invoice Header${APP}"
    sihx = f"{menorca}$Sales Invoice Header${APP}$ext"
    sc = colset(cur, sih)
    sel_bits = []
    for c in ("No_", "Posting Date", "Document Date", "Due Date", "Order No_", "Pre-Assigned No_",
              "External Document No_", "Your Reference", "No_ Series", "User ID", "Sell-to Customer No_"):
        if c in sc:
            sel_bits.append(f"RTRIM(CAST(h.{br(c)} AS nvarchar(80)))")
    print("SIH", " | ".join(c for c in ("No_", "Posting Date", "Document Date", "Due Date", "Order No_", "Pre-Assigned No_", "External Document No_", "Your Reference", "No_ Series", "User ID") if c in sc))
    cur.execute(f"SELECT {', '.join(sel_bits)} FROM {br(sih)} h WHERE RTRIM(h.[No_])='EX26-H1047'")
    print("|".join("" if v is None else str(v).strip() for v in cur.fetchone()))

    # compras Malla (cliente 20 es MALLA S.A. — empresa compradora puede ser Malla Publicidad)
    print("\n=== COMPRAS ligadas a EX26-H1047 o PR26-H0373 o MHC26-00384 ===")
    for co in companies(cur, "Purchase Header"):
        h = f"{co}$Purchase Header${APP}"
        x = f"{co}$Purchase Header${APP}$ext"
        hc2 = colset(cur, h)
        xc2 = colset(cur, x)
        vinv = "Vendor Invoice No_" if "Vendor Invoice No_" in hc2 else None
        your = "Your Reference" if "Your Reference" in hc2 else None
        proy2 = next((c for c in xc2 if c.startswith("Nº Proyecto$")), None)
        cto2 = next((c for c in xc2 if c.startswith("Nº Contrato$") and "Venta" not in c), None)
        parts = []
        if vinv:
            parts.append(f"RTRIM(h.{br(vinv)}) = 'EX26-H1047'")
        if your:
            parts.append(f"RTRIM(h.{br(your)}) IN ('EX26-H1047','MHC26-00384')")
        if proy2:
            parts.append(f"RTRIM(ISNULL(e.{br(proy2)}, '')) = 'PR26-H0373'")
        if cto2:
            parts.append(f"RTRIM(ISNULL(e.{br(cto2)}, '')) = 'MHC26-00384'")
        cur.execute(
            f"""
            SELECT h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Buy-from Vendor Name]),
                   h.[Posting Date],
                   {('RTRIM(h.' + br(vinv) + ')' if vinv else "''")},
                   {('RTRIM(ISNULL(e.' + br(proy2) + ', \'\'))' if proy2 else "''")},
                   {('RTRIM(ISNULL(e.' + br(cto2) + ', \'\'))' if cto2 else "''")}
            FROM {br(h)} h
            LEFT JOIN {br(x)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
            WHERE {" OR ".join(parts)}
            """
        )
        rows = cur.fetchall()
        if rows:
            print(f"  ABIERTA {co} {len(rows)}")
            for r in rows:
                print("   ", "|".join("" if v is None else str(v).strip() for v in r))

    for co in companies(cur, "Purch_ Inv_ Header"):
        h = f"{co}$Purch_ Inv_ Header${APP}"
        x = f"{co}$Purch_ Inv_ Header${APP}$ext"
        hc2 = colset(cur, h)
        xc2 = colset(cur, x)
        vinv = "Vendor Invoice No_" if "Vendor Invoice No_" in hc2 else None
        proy2 = next((c for c in xc2 if c.startswith("Nº Proyecto$")), None)
        cto2 = next((c for c in xc2 if c.startswith("Nº Contrato$") and "Venta" not in c), None)
        parts = []
        if vinv:
            parts.append(f"RTRIM(h.{br(vinv)}) = 'EX26-H1047'")
        if proy2:
            parts.append(f"RTRIM(ISNULL(e.{br(proy2)}, '')) = 'PR26-H0373'")
        if cto2:
            parts.append(f"RTRIM(ISNULL(e.{br(cto2)}, '')) = 'MHC26-00384'")
        if not parts:
            continue
        cur.execute(
            f"""
            SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Buy-from Vendor Name]),
                   {('RTRIM(h.' + br(vinv) + ')' if vinv else "''")},
                   {('RTRIM(ISNULL(e.' + br(proy2) + ', \'\'))' if proy2 else "''")},
                   {('RTRIM(ISNULL(e.' + br(cto2) + ', \'\'))' if cto2 else "''")}
            FROM {br(h)} h
            LEFT JOIN {br(x)} e ON e.[No_]=h.[No_]
            WHERE {" OR ".join(parts)}
            """
        )
        rows = cur.fetchall()
        if rows:
            print(f"  REG {co} {len(rows)}")
            for r in rows:
                print("   ", "|".join("" if v is None else str(v).strip() for v in r))

    # proyecto espejo
    print("\n=== JOB PR26-M2174 / PR26-H0373 ===")
    for co in companies(cur, "Job"):
        j = f"{co}$Job${APP}"
        jx = f"{co}$Job${APP}$ext"
        jc = colset(cur, j)
        jxc = colset(cur, jx)
        origen_cols = [c for c in jxc if "Origen" in c or "original" in c.lower() or "Empresa" in c]
        cur.execute(f"SELECT RTRIM([No_]), RTRIM([Description]), RTRIM([Bill-to Customer No_]) FROM {br(j)} WHERE RTRIM([No_]) IN ('PR26-M2174','PR26-H0373')")
        rows = cur.fetchall()
        if not rows:
            # buscar por campo origen
            for oc in origen_cols:
                if "Proyecto" not in oc and "original" not in oc.lower():
                    continue
                cur.execute(
                    f"SELECT RTRIM(e.[No_]), RTRIM(ISNULL(e.{br(oc)}, '')) FROM {br(jx)} e WHERE RTRIM(ISNULL(e.{br(oc)}, '')) IN ('PR26-M2174','PR26-H0373')"
                )
                hit = cur.fetchall()
                if hit:
                    print(f"  {co} via {oc}: {hit}")
            continue
        print(f"  {co}: {rows}")
        if origen_cols:
            print("    origen cols", origen_cols[:12])
            for (no, *_rest) in rows:
                bits = ", ".join(f"RTRIM(CAST({br(c)} AS nvarchar(60)))" for c in origen_cols[:8])
                cur.execute(f"SELECT {bits} FROM {br(jx)} WHERE RTRIM([No_])=?", no)
                one = cur.fetchone()
                if one:
                    print("   ", no, list(zip([c.split('$')[0] for c in origen_cols[:8]], [str(v).strip() if v else '' for v in one])))

    cn.close()


if __name__ == "__main__":
    main()
