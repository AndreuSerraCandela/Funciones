# -*- coding: utf-8 -*-
"""Solo lectura: BAROK MPC26-01643/01780 y Son Valenti GRC26-00296."""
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


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()
    cto = f"Nº Contrato${EXT}"
    proy = f"Nº Proyecto${EXT}"
    estado = f"Estado${EXT}"

    for co, docs in ((MALLA, ("MPC26-01643", "MPC26-01780")), (GREPSA, ("GRC26-00296",))):
        sh = f"{co}$Sales Header${APP}"
        she = f"{co}$Sales Header${APP}$ext"
        sl = f"{co}$Sales Line${APP}"
        print(f"\n======== {co} CONTRATOS / DOCS ========")
        # estado column may be on ext
        ec = colset(cur, she)
        est_sel = f"e.{br(estado)}" if estado in ec else "NULL"
        cur.execute(
            f"""
            SELECT h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Sell-to Customer No_]),
                   RTRIM(h.[Sell-to Customer Name]), h.[Posting Date],
                   RTRIM(ISNULL(e.{br(cto)}, '')), RTRIM(ISNULL(e.{br(proy)}, '')),
                   {est_sel},
                   (SELECT COUNT(*) FROM {br(sl)} l
                     WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
            FROM {br(sh)} h
            LEFT JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
            WHERE RTRIM(h.[No_]) IN ({",".join("?" for _ in docs)})
               OR RTRIM(ISNULL(e.{br(cto)}, '')) IN ({",".join("?" for _ in docs)})
            ORDER BY h.[Document Type], h.[No_]
            """,
            tuple(docs) + tuple(docs),
        )
        rows = cur.fetchall()
        print("tipo|no|cli|nombre|posting|contrato|proyecto|estado|lineas")
        for r in rows:
            print("|".join("" if v is None else str(v).strip() for v in r))

        print("-- lineas con importe o qty a facturar --")
        nos = [r[1] for r in rows]
        if not nos:
            continue
        cur.execute(
            f"""
            SELECT l.[Document Type], RTRIM(l.[Document No_]), l.[Line No_], l.[Type],
                   RTRIM(l.[No_]), RTRIM(l.[Description]), l.[Quantity],
                   l.[Qty_ to Invoice], l.[Quantity Invoiced], l.[Unit Price], l.[Line Amount],
                   RTRIM(l.[Job No_])
            FROM {br(sl)} l
            WHERE RTRIM(l.[Document No_]) IN ({",".join("?" for _ in nos)})
            ORDER BY l.[Document Type], l.[Document No_], l.[Line No_]
            """,
            tuple(nos),
        )
        for r in cur.fetchall():
            qty = r[6] or 0
            qinv = r[7] or 0
            amt = r[10] or 0
            if qty or qinv or amt:
                print("|".join("" if v is None else str(v).strip() for v in r))

    # jobs
    print("\n======== PROYECTOS ========")
    for co, jobs in (
        (MALLA, ("PR26-M2377", "PR26-M2545")),
        (GREPSA, ("PR26-G0928", "PR26-G0353")),
    ):
        j = f"{co}$Job${APP}"
        jx = f"{co}$Job${APP}$ext"
        origen = f"Proyecto en empresa Origen${EXT}"
        emp = f"Empresa Origen${EXT}"
        cur.execute(
            f"""
            SELECT RTRIM(j.[No_]), RTRIM(j.[Description]), RTRIM(j.[Bill-to Customer No_]),
                   RTRIM(ISNULL(e.{br(origen)}, '')), RTRIM(ISNULL(e.{br(emp)}, ''))
            FROM {br(j)} j
            LEFT JOIN {br(jx)} e ON e.[No_]=j.[No_]
            WHERE RTRIM(j.[No_]) IN ({",".join("?" for _ in jobs)})
            """,
            jobs,
        )
        print(co)
        for r in cur.fetchall():
            print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    # reservas
    print("\n======== RESERVAS ========")
    for co, jobs in (
        (MALLA, ("PR26-M2377", "PR26-M2545")),
        (GREPSA, ("PR26-G0928", "PR26-G0353")),
    ):
        t = f"{co}$Reserva${APP}"
        # table id 7001199 might be company$Reserva$app OR a custom name
        cur.execute("SELECT name FROM sys.tables WHERE name LIKE ?", f"{co}$%Reserva%{APP}")
        tables = [r[0] for r in cur.fetchall() if not r[0].endswith("$ext") and "Diario" not in r[0]]
        print(co, "tablas", tables)
        for tname in tables:
            cs = colset(cur, tname)
            pcol = next((c for c in cs if c in ("Nº Proyecto", "N_ Proyecto", "Nº proyecto")), None)
            if not pcol:
                # extension?
                continue
            rcol = "Nº Reserva" if "Nº Reserva" in cs else ("Nº Recurso" if "Nº Recurso" in cs else None)
            rec = "Nº Recurso" if "Nº Recurso" in cs else None
            fi = "Fecha inicio" if "Fecha inicio" in cs else None
            ff = "Fecha fin" if "Fecha fin" in cs else None
            sel = ["RTRIM(" + br(pcol) + ")"]
            for c in (rcol, rec, fi, ff, "Descripción", "Estado"):
                if c and c in cs:
                    sel.append(br(c))
            cur.execute(
                f"""
                SELECT {", ".join(sel)}
                FROM {br(tname)}
                WHERE RTRIM({br(pcol)}) IN ({",".join("?" for _ in jobs)})
                """,
                jobs,
            )
            rows = cur.fetchall()
            print(f"  {tname}: {len(rows)}")
            for r in rows[:40]:
                print("   ", "|".join("" if v is None else str(v).strip() for v in r))

    # borrador GRV26-02768 explicito
    print("\n======== GRV26-02768 ========")
    sh = f"{GREPSA}$Sales Header${APP}"
    sl = f"{GREPSA}$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT h.[Document Type], RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Sell-to Customer Name]),
               RTRIM(ISNULL(e.{br(cto)}, '')), RTRIM(ISNULL(e.{br(proy)}, ''))
        FROM {br(sh)} h
        LEFT JOIN {br(f"{GREPSA}$Sales Header${APP}$ext")} e
          ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(h.[No_])='GRV26-02768'
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))
    cur.execute(
        f"""
        SELECT [Line No_], [Type], RTRIM([No_]), RTRIM([Description]), [Quantity],
               [Qty_ to Invoice], [Quantity Invoiced], [Unit Price], [Line Amount]
        FROM {br(sl)}
        WHERE [Document Type]=2 AND RTRIM([Document No_])='GRV26-02768'
        ORDER BY [Line No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    cn.close()


if __name__ == "__main__":
    main()
