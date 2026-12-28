# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV_PATH = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
MASTER = "Malla Publicidad"
MALLA_APP = "7a7d3479-e693-4f3d-8336-aac424523182"
STD = "437dbf0e-84ff-417a-965d-ed2bb9650972"
USER = "GRUPOMALLA\\FRANCISCO.LLABRES"


def load_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def main():
    env = load_env(ENV_PATH)
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
        f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};"
        "TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()

    detalle_tbl = f"[{MASTER}$Detalle Fechas x Usuario${MALLA_APP}]"
    us_tbl = f"[{MASTER}$User Setup${STD}]"
    us_ext = f"[{MASTER}$User Setup${STD}$ext]"

    print("=== Tablas ===")
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE ?",
        f"%Detalle Fechas x Usuario%",
    )
    for r in cur.fetchall():
        print(r[0])

    print("\n=== Columnas Detalle (Nombre Esquema, Usuario, Linea, Fecha) ===")
    cur.execute(
        """
        SELECT c.name
        FROM sys.columns c
        INNER JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name LIKE ?
          AND (c.name LIKE '%Nombre Esquema%' OR c.name IN ('Usuario','Linea','Fecha','Total'))
        ORDER BY c.column_id
        """,
        f"{MASTER}$Detalle Fechas x Usuario${MALLA_APP}",
    )
    det_cols = [r[0] for r in cur.fetchall()]
    for c in det_cols:
        print(c)

    print("\n=== Columnas User Setup ext EsquemaCuentas ===")
    cur.execute(
        """
        SELECT c.name
        FROM sys.columns c
        INNER JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ?
          AND c.name LIKE '%Esquema%'
        """,
        f"{MASTER}$User Setup${STD}$ext",
    )
    esq_cols = [r[0] for r in cur.fetchall()]
    for c in esq_cols:
        print(c)

    col_esquema = next((c for c in det_cols if "Nombre Esquema" in c), None)
    if not col_esquema:
        print("No se encontró columna Nombre Esquema")
        cn.close()
        return

    col_esq_setup = esq_cols[0] if esq_cols else None

    print("\n=== PK columnas User Setup ext ===")
    cur.execute(
        """
        SELECT c.name
        FROM sys.columns c
        INNER JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ?
        ORDER BY c.column_id
        """,
        f"{MASTER}$User Setup${STD}$ext",
    )
    ext_cols = [r[0] for r in cur.fetchall()]
    print(ext_cols[:15])

    filtro_col = f"FiltroFechas${MALLA_APP}"

    print("\n=== User Setup Francisco std ===")
    cur.execute(f"SELECT * FROM {us_tbl} WHERE [User ID] LIKE '%LLABRES%'")
    cols = [d[0] for d in cur.description]
    for row in cur.fetchall():
        d = dict(zip(cols, row))
        print(
            "std:",
            d.get("User ID"),
            "vendedor=",
            d.get(next((c for c in cols if "Salespers" in c), ""), "?"),
        )

    print(f"\n=== User Setup Francisco ext (campos Malla) ===")
    if col_esq_setup:
        sql = f"""
        SELECT [User ID], [{col_esq_setup}] AS EsquemaCuentas, [{filtro_col}] AS FiltroFechas
        FROM {us_ext}
        WHERE [User ID] LIKE '%FRANCISCO%LLABRES%'
        """
    else:
        sql = f"SELECT [User ID] FROM {us_tbl} WHERE [User ID] LIKE '%FRANCISCO%LLABRES%'"
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    for row in rows:
        print(dict(zip(cols, row)))

    print(f"\n=== Detalle Fechas Francisco (todas las filas) ===")
    sql = f"""
    SELECT Usuario, Linea, Fecha, [{col_esquema}] AS NombreEsquema, Total
    FROM {detalle_tbl}
    WHERE Usuario LIKE '%FRANCISCO%LLABRES%'
    ORDER BY Linea, Fecha
    """
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    print(f"Total filas: {len(rows)}")
    empty_esq = [r for r in rows if not r[3] or str(r[3]).strip() == ""]
    print(f"Filas con Nombre Esquema vacío: {len(empty_esq)}")
    for row in empty_esq[:20]:
        print("  VACIO:", dict(zip(cols, row)))
    if rows:
        print("Primeras 5 filas:")
        for row in rows[:5]:
            print(dict(zip(cols, row)))

    print("\n=== Cualquier usuario con Nombre Esquema vacío en Detalle ===")
    sql = f"""
    SELECT Usuario, COUNT(*) AS cnt
    FROM {detalle_tbl}
    WHERE [{col_esquema}] = '' OR [{col_esquema}] IS NULL
    GROUP BY Usuario
    ORDER BY cnt DESC
    """
    cur.execute(sql)
    for r in cur.fetchall():
        print(r[0], r[1])

    if col_esq_setup:
        print("\n=== Usuarios Malla Publicidad con EsquemaCuentas relleno (muestra) ===")
        sql = f"""
        SELECT TOP 15 [User ID], [{col_esq_setup}]
        FROM {us_ext}
        WHERE [{col_esq_setup}] <> '' AND [{col_esq_setup}] IS NOT NULL
        ORDER BY [User ID]
        """
        cur.execute(sql)
        for r in cur.fetchall():
            print(r)

    cn.close()


def scan_all_companies():
    env = load_env(ENV_PATH)
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={env['SQL_SERVER']};DATABASE={env['SQL_DATABASE']};"
        f"UID={env['SQL_USER']};PWD={env['SQL_PASSWORD']};"
        "TrustServerCertificate=yes;",
        timeout=90,
    )
    cur = cn.cursor()
    col = f"EsquemaCuentas${MALLA_APP}"
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE ? AND name LIKE ?",
        "%User Setup%",
        f"%{STD}$ext",
    )
    tables = [r[0] for r in cur.fetchall()]
    print("\n=== Francisco EsquemaCuentas en TODAS las empresas (solo no vacío) ===")
    for t in tables:
        company = t.split("$")[0]
        sql = f"SELECT [User ID], [{col}] FROM [{t}] WHERE [User ID] LIKE '%LLABRES%'"
        try:
            cur.execute(sql)
            for uid, esq in cur.fetchall():
                print(f"{company!r}: {uid!r} -> {esq!r}")
        except pyodbc.Error as e:
            print(f"skip {company}: {e}")
    cn.close()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "all":
        scan_all_companies()
    else:
        main()