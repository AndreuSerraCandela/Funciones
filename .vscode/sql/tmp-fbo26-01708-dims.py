# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA = "Ibiza Publicidad, S_A_"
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
    dv = f"{IBIZA}$Dimension Value${APP}"
    print("=== valores dimension en Ibiza ===")
    cur.execute(
        f"""
        SELECT RTRIM([Dimension Code]), RTRIM([Code]), RTRIM([Name])
        FROM {br(dv)}
        WHERE RTRIM([Code]) IN ('EXTERIOR','38','120','1086','0001','0108','1020')
        ORDER BY [Dimension Code], [Code]
        """
    )
    for r in cur.fetchall():
        print(" | ".join(str(v).strip() for v in r))

    ple = f"{IBIZA}$Purchase Line${APP}$ext"
    print("\n=== ext linea FBO ===")
    cur.execute(f"SELECT * FROM {br(ple)} WHERE RTRIM([Document No_])='FBO26-01708' AND [Line No_]=10000")
    row = cur.fetchone()
    cols = [d[0] for d in cur.description]
    for c, v in zip(cols, row):
        if c.startswith("$") or c == "timestamp":
            continue
        s = "" if v is None else str(v).strip()
        if s in ("", "0", "0E-20", "False", "1753-01-01 00:00:00"):
            continue
        print(f"  {c.split('$')[0]} = {s}")

    print("\n=== tipo recurso MEDIANERA en Ibiza ===")
    t = f"{IBIZA}$Tipo Recurso${EXT}"
    cur.execute(f"SELECT RTRIM([Code]), RTRIM([Description]) FROM {br(t)} WHERE RTRIM([Code])='MEDIANERA'")
    print(cur.fetchall())

    print("\n=== columnas resource sin default ===")
    cur.execute(
        """
        SELECT COLUMN_NAME, IS_NULLABLE, DATA_TYPE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ? AND IS_NULLABLE='NO' AND COLUMN_DEFAULT IS NULL
        ORDER BY ORDINAL_POSITION
        """,
        f"{IBIZA}$Resource${APP}",
    )
    for r in cur.fetchall():
        print(" ", r[0], r[2])
    cn.close()


if __name__ == "__main__":
    main()
