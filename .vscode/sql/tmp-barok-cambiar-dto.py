# -*- coding: utf-8 -*-
"""El descuento de los borradores BAROK pasa a GRDTO. X VOLUMEN, que sí tiene producciones."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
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
        timeout=60, autocommit=False,
    )
    cur = cn.cursor()
    sl = f"{MALLA}$Sales Line${APP}"
    cur.execute(
        f"""
        UPDATE {br(sl)}
           SET [No_] = 'GRDTO. X VOLUMEN'
         WHERE [Line No_] = 61000
           AND RTRIM([No_]) = 'DTO. X VOLUMEN'
           AND (
                RTRIM([Document No_]) = 'MPC26-01643'
                OR [Document No_] BETWEEN 'ML269420' AND 'ML269431'
           )
        """
    )
    print("lineas cambiadas", cur.rowcount)
    if cur.rowcount != 13:
        raise SystemExit(f"ABORT: {cur.rowcount} en vez de 13")
    cur.execute(
        f"""
        SELECT RTRIM([Document No_]), [Document Type], RTRIM([No_]), [Line Amount]
        FROM {br(sl)}
        WHERE [Line No_]=61000
          AND (RTRIM([Document No_])='MPC26-01643' OR [Document No_] BETWEEN 'ML269420' AND 'ML269431')
        ORDER BY [Document Type], [Document No_]
        """
    )
    for r in cur.fetchall():
        print("|".join(str(v).strip() for v in r))
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
