# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"


def main():
    e = {}
    for line in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            e[k.strip()] = v.strip()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()
    APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
    tables = {
        "PO": f"{CO}$Purchase Header${APP}",
        "POext": f"{CO}$Purchase Header${EXT}",
        "Rcpt": f"{CO}$Purch_ Rcpt_ Header${APP}",
        "RcptExt": f"{CO}$Purch_ Rcpt_ Header${EXT}",
    }
    for label, tbl in tables.items():
        doc = "PC26-00279" if label == "PO" else "ALCO26-0769"
        cur.execute(
            "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id "
            "WHERE t.name=?",
            tbl,
        )
        allc = [r[0] for r in cur.fetchall()]
        if not allc:
            print(f"{label}: tabla no existe")
            continue
        proy_cols = [c for c in allc if "Proyecto" in c or "proyecto" in c.lower()]
        if label == "POext":
            print(f"PO ext cols proyecto:", proy_cols[:10])
        for c in proy_cols:
            cur.execute(f"SELECT [{c}] FROM [{tbl}] WHERE [No_]=?", doc)
            row = cur.fetchone()
            print(f"{label} {doc} [{c}] = {row[0] if row else None!r}")

    rsv = f"{CO}$Reserva${EXT}"
    cur.execute(f"SELECT COUNT(*) FROM [{rsv}] WHERE [Nº Proyecto]='KKDLVK'")
    print("Reservas con proyecto KKDLVK:", cur.fetchone()[0])
    cn.close()


if __name__ == "__main__":
    main()