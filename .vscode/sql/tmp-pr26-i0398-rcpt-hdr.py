# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"


def main():
    e = {k.strip(): v.strip() for line in ENV.read_text(encoding="utf-8").splitlines() if "=" in line and not line.strip().startswith("#") for k, v in [line.split("=", 1)]}
    cn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()
    cur.execute(
        "SELECT name FROM sys.tables WHERE name LIKE ?",
        f"{CO}%Purchase Header%",
    )
    print("Tables:", [r[0] for r in cur.fetchall()])
    for tbl in [
        f"{CO}$Purch_ Rcpt_ Header${APP}",
        f"{CO}$Purchase Header${APP}",
        f"{CO}$Purchase Header${APP}$ext",
        f"{CO}$Purch_ Rcpt_ Header${APP}$ext",
    ]:
        cur.execute("SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id WHERE t.name=?", tbl)
        cols = [r[0] for r in cur.fetchall()]
        proy = [c for c in cols if "royect" in c or "Proyect" in c or "Contrat" in c]
        print(tbl.split("$")[1], "cols:", proy)
        doc = "ALCO26-0769" if "Rcpt" in tbl else "PC26-00279"
        if proy:
            sel = ", ".join(f"[{c}]" for c in proy)
            cur.execute(f"SELECT {sel} FROM [{tbl}] WHERE [No_]=?", doc)
            print(" ", doc, cur.fetchone())
    cn.close()


if __name__ == "__main__":
    main()