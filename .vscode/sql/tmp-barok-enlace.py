# -*- coding: utf-8 -*-
"""Estado actual de borradores BAROK y enlace venta-compra."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"


def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name):
    return "[" + name.replace("]", "]]") + "]"


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=60,
    )
    cur = cn.cursor()
    cto = f"Nº Contrato${EXT}"
    proy = f"Nº Proyecto${EXT}"
    doc_compra = f"Doc Intercompany Compra${EXT}"
    sh = f"{MALLA}$Sales Header${APP}"
    she = f"{MALLA}$Sales Header${APP}$ext"
    sl = f"{MALLA}$Sales Line${APP}"
    sle = f"{MALLA}$Sales Line${APP}$ext"
    ph = f"{MALLA}$Purchase Header${APP}"
    px = f"{MALLA}$Purchase Header${APP}$ext"
    pl = f"{MALLA}$Purchase Line${APP}"
    ple = f"{MALLA}$Purchase Line${APP}$ext"

    print("=== VENTAS por contrato ===")
    cur.execute(
        f"""
        SELECT RTRIM(ISNULL(e.{br(cto)}, h.[No_])), h.[Document Type], COUNT(*)
        FROM {br(sh)} h
        LEFT JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(h.[No_]) IN ('MPC26-01643','MPC26-01780')
           OR RTRIM(ISNULL(e.{br(cto)}, '')) IN ('MPC26-01643','MPC26-01780')
        GROUP BY RTRIM(ISNULL(e.{br(cto)}, h.[No_])), h.[Document Type]
        ORDER BY 1, 2
        """
    )
    for r in cur.fetchall():
        print(r)

    print("\n=== Borradores venta ML269420-431 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(ISNULL(e.{br(cto)}, '')),
               RTRIM(ISNULL(e.{br(proy)}, '')), RTRIM(h.[Your Reference])
        FROM {br(sh)} h
        JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'ML269420' AND 'ML269431'
        ORDER BY h.[No_]
        """
    )
    ventas = cur.fetchall()
    print("n", len(ventas))
    for r in ventas:
        print("|".join("" if v is None else str(v)[:22] for v in r))

    print("\n=== Doc Intercompany Compra en lineas de esos borradores ===")
    cur.execute(
        f"""
        SELECT RTRIM(l.[Document No_]), COUNT(*) AS lineas,
               SUM(CASE WHEN RTRIM(ISNULL(x.{br(doc_compra)}, '')) <> '' THEN 1 ELSE 0 END) AS con_compra,
               MIN(RTRIM(ISNULL(x.{br(doc_compra)}, ''))) AS ejemplo
        FROM {br(sl)} l
        LEFT JOIN {br(sle)} x ON x.[Document Type]=l.[Document Type]
          AND x.[Document No_]=l.[Document No_] AND x.[Line No_]=l.[Line No_]
        WHERE l.[Document Type]=2 AND l.[Document No_] BETWEEN 'ML269420' AND 'ML269431'
          AND l.[Type] <> 0
        GROUP BY l.[Document No_]
        ORDER BY l.[Document No_]
        """
    )
    for r in cur.fetchall():
        print("|".join(str(v) for v in r))

    print("\n=== Compras FBO26-05588-05598 ===")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Posting Date], RTRIM(ISNULL(e.{br(cto)}, '')),
               RTRIM(ISNULL(e.{br(proy)}, '')), RTRIM(h.[Vendor Invoice No_]),
               RTRIM(h.[Your Reference])
        FROM {br(ph)} h
        JOIN {br(px)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND h.[No_] BETWEEN 'FBO26-05588' AND 'FBO26-05598'
        ORDER BY h.[No_]
        """
    )
    compras = cur.fetchall()
    print("n", len(compras))
    for r in compras:
        print("|".join("" if v is None else str(v)[:40] for v in r))

    # campos de linea de compra que puedan apuntar a la factura de venta
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND (c.name LIKE '%Venta%' OR c.name LIKE '%Inter%' OR c.name LIKE '%Doc%')
        """,
        ple,
    )
    print("cols linea compra", [r[0].split("$")[0] for r in cur.fetchall()])
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND (c.name LIKE '%Venta%' OR c.name LIKE '%Inter%' OR c.name LIKE '%Factura%')
        """,
        px,
    )
    print("cols cab compra", [r[0].split("$")[0] for r in cur.fetchall()])

    venta_doc = next((c for c in [
        f"Doc. Itercompany Venta${EXT}",
    ]), None)
    # leer un par de lineas de compra
    cols = [r[0] for r in cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND c.name LIKE '%Venta%'
        """,
        ple,
    ).fetchall()] if False else []

    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? AND (c.name LIKE '%5010%' OR c.name LIKE 'Doc%' OR c.name LIKE '%Venta%' OR c.name LIKE '%Contrato%')
        """,
        ple,
    )
    ple_cols = [r[0] for r in cur.fetchall()]
    print("ple", [c.split("$")[0] for c in ple_cols])
    docv = next((c for c in ple_cols if c.startswith("Doc")), None)
    ctov = next((c for c in ple_cols if "Contrato Origen" in c), None)
    print("\n=== Muestra lineas compra 05588 ===")
    extra = ""
    if docv:
        extra += f", RTRIM(ISNULL(x.{br(docv)}, ''))"
    if ctov:
        extra += f", RTRIM(ISNULL(x.{br(ctov)}, ''))"
    cur.execute(
        f"""
        SELECT RTRIM(l.[Document No_]), l.[Line No_], RTRIM(l.[No_]), RTRIM(l.[Job No_]) {extra}
        FROM {br(pl)} l
        LEFT JOIN {br(ple)} x ON x.[Document Type]=l.[Document Type]
          AND x.[Document No_]=l.[Document No_] AND x.[Line No_]=l.[Line No_]
        WHERE l.[Document Type]=2 AND RTRIM(l.[Document No_])='FBO26-05588'
        ORDER BY l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v) for v in r))

    print("\n=== Muestra linea venta ML269420 con doc compra ===")
    cur.execute(
        f"""
        SELECT l.[Line No_], RTRIM(l.[No_]), RTRIM(l.[Job No_]),
               RTRIM(ISNULL(x.{br(doc_compra)}, ''))
        FROM {br(sl)} l
        LEFT JOIN {br(sle)} x ON x.[Document Type]=l.[Document Type]
          AND x.[Document No_]=l.[Document No_] AND x.[Line No_]=l.[Line No_]
        WHERE l.[Document Type]=2 AND RTRIM(l.[Document No_])='ML269420' AND l.[Type]<>0
        ORDER BY l.[Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v) for v in r))

    cn.close()


if __name__ == "__main__":
    main()
