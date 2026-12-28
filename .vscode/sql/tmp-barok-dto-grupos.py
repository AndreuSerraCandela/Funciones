# -*- coding: utf-8 -*-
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
        timeout=60,
    )
    cur = cn.cursor()
    rt = f"{MALLA}$Resource${APP}"
    sl = f"{MALLA}$Sales Line${APP}"
    campos = [
        "Gen_ Prod_ Posting Group", "VAT Prod_ Posting Group", "Gen_ Bus_ Posting Group",
        "VAT Bus_ Posting Group", "Shortcut Dimension 1 Code", "Shortcut Dimension 2 Code",
    ]
    print("RECURSOS")
    cur.execute(
        f"""
        SELECT RTRIM([No_]), RTRIM([Gen_ Prod_ Posting Group]), RTRIM([VAT Prod_ Posting Group]),
               RTRIM([Base Unit of Measure])
        FROM {br(rt)}
        WHERE RTRIM([No_]) IN ('DTO. X VOLUMEN','GRDTO. X VOLUMEN')
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))

    print("LINEAS")
    sel = ", ".join(f"RTRIM(l.{br(c)})" for c in campos)
    cur.execute(
        f"""
        SELECT RTRIM(l.[Document No_]), RTRIM(l.[No_]), RTRIM(l.[Description]), {sel}
        FROM {br(sl)} l
        WHERE l.[Line No_]=61000 AND RTRIM(l.[Document No_]) IN ('ML269420','MPC26-01643','MPC26-01780')
        """
    )
    for r in cur.fetchall():
        print("|".join("" if v is None else str(v).strip() for v in r))
    cn.close()


if __name__ == "__main__":
    main()
