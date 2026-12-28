# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV_PATH = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
MASTER = "Malla Publicidad"
MALLA_APP = "7a7d3479-e693-4f3d-8336-aac424523182"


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
    tname = f"{MASTER}$Detalle Fechas x Usuario${MALLA_APP}"
    detalle_tbl = f"[{tname}]"

    cur.execute(
        """
        SELECT c.name
        FROM sys.columns c
        INNER JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ?
        ORDER BY c.column_id
        """,
        tname,
    )
    cols = [r[0] for r in cur.fetchall()]
    print("Columnas:", cols)
    data_cols = [c for c in cols if c != "timestamp"]

    def br(c: str) -> str:
        return f"[{c}]"

    for pattern in ["%ANDREU%SERRA%", "%FRANCISCO%LLABRES%"]:
        sel = ", ".join(br(c) for c in data_cols)
        sql = f"SELECT {sel} FROM {detalle_tbl} WHERE Usuario LIKE ? ORDER BY Linea, Fecha"
        cur.execute(sql, pattern)
        rows = cur.fetchall()
        print(f"\nUsuario LIKE {pattern} -> {len(rows)} filas")
        for row in rows:
            print(dict(zip(data_cols, row)))

    cur.execute(
        """
        SELECT i.name, c.name, ic.key_ordinal
        FROM sys.indexes i
        JOIN sys.index_columns ic ON i.object_id = ic.object_id AND i.index_id = ic.index_id
        JOIN sys.columns c ON ic.object_id = c.object_id AND ic.column_id = c.column_id
        JOIN sys.tables t ON i.object_id = t.object_id
        WHERE t.name = ? AND i.is_primary_key = 1
        ORDER BY ic.key_ordinal
        """,
        tname,
    )
    print("\nPK:", cur.fetchall())

    cn.close()


if __name__ == "__main__":
    main()