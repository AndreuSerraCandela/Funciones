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
    for tbl in [f"{CO}$Purch_ Rcpt_ Line${APP}", f"{CO}$Purch_ Rcpt_ Line${APP}$ext", f"{CO}$Purchase Line${APP}$ext"]:
        cur.execute("SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id WHERE t.name=?", tbl)
        cols = [r[0] for r in cur.fetchall()]
        if not cols:
            continue
        print(tbl, "relevant:", [c for c in cols if "proy" in c.lower() or "linea" in c.lower() or "Recurso" in c or "Agrupado" in c])
        base = f"{CO}$Purch_ Rcpt_ Line${APP}"
        cur.execute(
            f"SELECT l.[Line No_], l.[No_], l.[Job No_] FROM [{base}] l "
            f"WHERE l.[Document No_]='ALCO26-0769' AND l.[Line No_]=666"
        )
        print("line base:", cur.fetchone())
        if tbl.endswith("$ext"):
            cur.execute(f"SELECT * FROM [{tbl}] WHERE [Document No_]='ALCO26-0769' AND [Line No_]=666")
            row = cur.fetchone()
            if row:
                print("ext vals:", dict(zip(cols, row)))
    cn.close()


if __name__ == "__main__":
    main()