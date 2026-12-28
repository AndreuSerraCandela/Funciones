# -*- coding: utf-8 -*-
"""Reservas, recursos y propuestas de BAROK y Son Valenti. Solo lectura."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
GREPSA = "Grepsa"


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


def cols(cur, table: str) -> list[str]:
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ? ORDER BY c.column_id
        """,
        table,
    )
    return [r[0] for r in cur.fetchall()]


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()

    print("=== TABLAS RESERVA ===")
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE '%Reserva%' AND name NOT LIKE '%Reservation%' AND name NOT LIKE '%$ext'"
    )
    for (n,) in cur.fetchall():
        if n.startswith("Malla Publicidad$") or n.startswith("Grepsa$"):
            print(" ", n)

    recs = (
        "GR22-1027-03", "GR22-1027-04", "GR22-1028-01", "GR22-1030-02", "GR22-1122-05",
        "DTO. X VOLUMEN", "GRDTO. X VOLUMEN", "MP111080000002",
    )
    print("\n=== RECURSOS Malla ===")
    rt = f"{MALLA}$Resource${APP}"
    rtx = f"{MALLA}$Resource${APP}$ext"
    emp = f"Empresa Origen${EXT}"
    norigen = f"Nº En Empresa origen${EXT}"
    cur.execute(
        f"""
        SELECT RTRIM(r.[No_]), RTRIM(r.[Name]),
               RTRIM(ISNULL(e.{br(emp)}, '')), RTRIM(ISNULL(e.{br(norigen)}, ''))
        FROM {br(rt)} r
        LEFT JOIN {br(rtx)} e ON e.[No_]=r.[No_]
        WHERE RTRIM(r.[No_]) IN ({",".join("?" for _ in recs)})
        """,
        recs,
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    # reservas custom
    for co in (GREPSA, MALLA):
        t = f"{co}$Reserva${EXT}"
        print(f"\n=== {t} existe? ===")
        cur.execute("SELECT 1 FROM sys.tables WHERE name=?", t)
        print(" ", bool(cur.fetchone()))
        if not cur.fetchone and False:
            pass
        cur.execute("SELECT 1 FROM sys.tables WHERE name=?", t)
        if not cur.fetchone():
            continue
        cs = cols(cur, t)
        pcol = "Nº Proyecto" if "Nº Proyecto" in cs else None
        print(" cols proyecto", [c for c in cs if "Proyecto" in c or "Recurso" in c or "Fecha" in c or "Reserva" in c][:20])
        if not pcol:
            continue
        cur.execute(
            f"""
            SELECT RTRIM([{pcol}]), RTRIM([Nº Recurso]), [Fecha inicio], [Fecha fin], [Estado]
            FROM {br(t)}
            WHERE RTRIM([{pcol}]) IN ('PR26-G0928','PR26-G0353','PR26-M2377','PR26-M2545')
            ORDER BY [{pcol}], [Nº Recurso]
            """
        )
        rows = cur.fetchall()
        print(" reservas", len(rows))
        for r in rows:
            print(" ", "|".join("" if v is None else str(v).strip() for v in r))

        # jobs grepsa ligados a los proyectos malla
    jx = f"{GREPSA}$Job${APP}$ext"
    porigen = f"Proyecto en empresa Origen${EXT}"
    eorig = f"Empresa Origen${EXT}"
    print("\n=== Jobs Grepsa cuyo origen es M2377 o M2545 ===")
    cur.execute(
        f"""
        SELECT RTRIM(e.[No_]), RTRIM(j.[Description]), RTRIM(ISNULL(e.{br(porigen)}, '')), RTRIM(ISNULL(e.{br(eorig)}, ''))
        FROM {br(jx)} e
        JOIN {br(f"{GREPSA}$Job${APP}")} j ON j.[No_]=e.[No_]
        WHERE RTRIM(ISNULL(e.{br(porigen)}, '')) IN ('PR26-M2377','PR26-M2545')
        """
    )
    for r in cur.fetchall():
        print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== Facturas propuestas ===")
    for co, docs in ((MALLA, ("MPC26-01643", "MPC26-01780")), (GREPSA, ("GRC26-00296",))):
        t = f"{co}$Facturas Propuestas${EXT}"
        cur.execute("SELECT 1 FROM sys.tables WHERE name=?", t)
        if not cur.fetchone():
            print(" no tabla", t)
            continue
        cur.execute(
            f"""
            SELECT RTRIM([No_ Contrato]), [No_ linea], [Fecha Factura], RTRIM([No_ Borrador Factura]),
                   [Importe sin IVA]
            FROM {br(t)}
            WHERE RTRIM([No_ Contrato]) IN ({",".join("?" for _ in docs)})
            ORDER BY [No_ Contrato], [No_ linea]
            """,
            docs,
        )
        rows = cur.fetchall()
        print(co, len(rows))
        for r in rows:
            print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    creada = f"Creada su facturación${EXT}"
    print("\n=== Flags cabecera ===")
    for co, no, dt in ((MALLA, "MPC26-01643", 1), (MALLA, "MPC26-01780", 1), (GREPSA, "GRC26-00296", 1), (GREPSA, "GRV26-02768", 2)):
        h = f"{co}$Sales Header${APP}"
        hx = f"{co}$Sales Header${APP}$ext"
        cur.execute(
            f"""
            SELECT RTRIM(h.[No_]), h.[Posting No_], h.[Status], e.{br(creada)},
                   RTRIM(e.{br(f"Nº Proyecto${EXT}")}), RTRIM(ISNULL(e.{br(f"Nº Contrato${EXT}")}, ''))
            FROM {br(h)} h
            JOIN {br(hx)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
            WHERE h.[Document Type]=? AND RTRIM(h.[No_])=?
            """,
            dt, no,
        )
        row = cur.fetchone()
        print(co, no, row)

    # line ext fields with proyecto on one draft line
    lx = f"{MALLA}$Sales Line${APP}$ext"
    interesting = [c for c in cols(cur, lx) if any(k in c for k in ("Proyecto", "Origen", "Contrato", "Empresa"))]
    print("\nline ext interes", [c.split("$")[0] for c in interesting])
    cn.close()


if __name__ == "__main__":
    main()
