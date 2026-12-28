# -*- coding: utf-8 -*-
"""Por qué no reparte DTO. X VOLUMEN en ML269420."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
GREPSA = "Grepsa"


def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(n):
    return "[" + n.replace("]", "]]") + "]"


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=60,
    )
    cur = cn.cursor()
    nlin = f"No linea proyecto${EXT}"
    prod = f"Producción${EXT}"
    emp = f"Empresa Origen${EXT}"
    norig = f"Nº En Empresa origen${EXT}"

    print("=== LINEA 61000 borradores y pedidos ===")
    sl = f"{MALLA}$Sales Line${APP}"
    sle = f"{MALLA}$Sales Line${APP}$ext"
    cur.execute(
        f"""
        SELECT l.[Document Type], RTRIM(l.[Document No_]), RTRIM(l.[No_]),
               l.[Quantity], l.[Qty_ to Invoice], l.[Unit Price], l.[Line Amount],
               RTRIM(l.[Job No_]), x.{br(nlin)}
        FROM {br(sl)} l
        LEFT JOIN {br(sle)} x ON x.[Document Type]=l.[Document Type]
          AND x.[Document No_]=l.[Document No_] AND x.[Line No_]=l.[Line No_]
        WHERE l.[Line No_]=61000
          AND (RTRIM(l.[Document No_]) IN ('MPC26-01643','MPC26-01780')
               OR l.[Document No_] BETWEEN 'ML269420' AND 'ML269431')
        ORDER BY l.[Document Type], l.[Document No_]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== RECURSOS dto ===")
    for co in (MALLA, GREPSA):
        rt = f"{co}$Resource${APP}"
        rx = f"{co}$Resource${APP}$ext"
        cur.execute(
            f"""
            SELECT '{co}', RTRIM(r.[No_]), e.{br(prod)}, RTRIM(ISNULL(e.{br(emp)}, '')),
                   RTRIM(ISNULL(e.{br(norig)}, ''))
            FROM {br(rt)} r
            LEFT JOIN {br(rx)} e ON e.[No_]=r.[No_]
            WHERE RTRIM(r.[No_]) IN ('DTO. X VOLUMEN','GRDTO. X VOLUMEN')
            """
        )
        for r in cur.fetchall():
            print("|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== PLANNING LINE produccion ===")
    for co, jobs in ((MALLA, ("PR26-M2377", "PR26-M2545")), (GREPSA, ("PR26-G0872", "PR26-G0928"))):
        t = f"{co}$Job Planning Line${APP}"
        cur.execute(
            f"""
            SELECT '{co}', RTRIM([Job No_]), [Line No_], RTRIM([No_]), RTRIM([Description]),
                   [Quantity], [Line Amount]
            FROM {br(t)}
            WHERE RTRIM([Job No_]) IN ({",".join("?" for _ in jobs)})
              AND (RTRIM([No_]) LIKE '%DTO%' OR [Line No_] IN (60000, 61000))
            ORDER BY [Job No_], [Line No_]
            """,
            jobs,
        )
        rows = cur.fetchall()
        print(co, "hits", len(rows))
        for r in rows:
            print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== PRODUCCIONES RELACIONADAS ===")
    for co, jobs in ((MALLA, ("PR26-M2377", "PR26-M2545")), (GREPSA, ("PR26-G0872", "PR26-G0928"))):
        t = f"{co}$Produccines Relacionadas${EXT}"
        cur.execute(
            f"""
            SELECT '{co}', RTRIM([Job No_]), [Line No_], RTRIM([No_]),
                   RTRIM([Job No_2]), [Line No_2], RTRIM([No_2]), RTRIM([Empresa])
            FROM {br(t)}
            WHERE RTRIM([Job No_]) IN ({",".join("?" for _ in jobs)})
               OR RTRIM([Job No_2]) IN ({",".join("?" for _ in jobs)})
            ORDER BY [Job No_], [Line No_], [No_2]
            """,
            jobs + jobs,
        )
        rows = cur.fetchall()
        print(co, "hits", len(rows))
        for r in rows:
            print(" ", "|".join("" if v is None else str(v).strip() for v in r))

    print("\n=== RESERVAS grepsa G0928 con nº ===")
    t = f"{GREPSA}$Reserva${EXT}"
    cur.execute(
        f"""
        SELECT [Nº Reserva], RTRIM([Nº Recurso]), RTRIM([Nº Proyecto]), [Nº linea proyecto]
        FROM {br(t)}
        WHERE RTRIM([Nº Proyecto]) IN ('PR26-G0928','PR26-G0872')
        ORDER BY [Nº Proyecto], [Nº Recurso]
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))
    cn.close()


if __name__ == "__main__":
    main()
