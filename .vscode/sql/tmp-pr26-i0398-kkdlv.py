# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"


def main():
    e = {k.strip(): v.strip() for line in ENV.read_text(encoding="utf-8").splitlines() if "=" in line and not line.strip().startswith("#") for k, v in [line.split("=", 1)]}
    cn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
    )
    cur = cn.cursor()
    rsv = f"{CO}$Reserva${EXT}"
    for code in ("KKDLVK", "KKDLVC"):
        cur.execute(f"SELECT COUNT(*) FROM [{rsv}] WHERE [Nº Proyecto]=?", code)
        print(f"Reservas {code}:", cur.fetchone()[0])
    rel = f"{CO}$Produccines Relacionadas${EXT}"
    for code in ("KKDLVK", "KKDLVC", "PR26-I0398"):
        cur.execute(f"SELECT COUNT(*) FROM [{rel}] WHERE [Job No_]=?", code)
        print(f"Prod.rel {code}:", cur.fetchone()[0])
    cn.close()


if __name__ == "__main__":
    main()