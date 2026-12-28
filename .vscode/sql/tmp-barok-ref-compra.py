# -*- coding: utf-8 -*-
"""Deja la referencia de las compras BAROK en el proyecto nuevo."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
PURCH = [f"FBO26-{n:05d}" for n in range(5588, 5599)]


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
        timeout=60, autocommit=False,
    )
    cur = cn.cursor()
    ph = f"{MALLA}$Purchase Header${APP}"
    marks = ",".join("?" for _ in PURCH)
    cur.execute(
        f"""
        SELECT RTRIM([No_]), RTRIM([Your Reference]), RTRIM([Posting Description])
        FROM {br(ph)}
        WHERE [Document Type]=2 AND RTRIM([No_]) IN ({marks})
        ORDER BY [No_]
        """,
        tuple(PURCH),
    )
    rows = cur.fetchall()
    print("antes", len(rows))
    for r in rows:
        print("|".join("" if v is None else str(v) for v in r))
    cur.execute(
        f"""
        UPDATE {br(ph)}
           SET [Your Reference] = REPLACE([Your Reference], 'PR26-M2377', 'PR26-M2545'),
               [Posting Description] = REPLACE([Posting Description], 'PR26-M2377', 'PR26-M2545')
         WHERE [Document Type]=2 AND RTRIM([No_]) IN ({marks})
           AND ([Your Reference] LIKE '%PR26-M2377%' OR [Posting Description] LIKE '%PR26-M2377%')
        """,
        tuple(PURCH),
    )
    print("actualizadas", cur.rowcount)
    cn.commit()
    cn.close()


if __name__ == "__main__":
    main()
