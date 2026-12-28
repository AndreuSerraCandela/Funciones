# -*- coding: utf-8 -*-
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
CO = "Ibiza Publicidad, S_A_"
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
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
    pla = f"{CO}$Purchase Line Archive${APP}"
    cur.execute(
        "SELECT c.name FROM sys.columns c JOIN sys.tables t ON c.object_id=t.object_id WHERE t.name=?",
        pla,
    )
    cols = [r[0] for r in cur.fetchall()]
    want = [
        "Line No_", "No_", "Description", "Job No_", "Amount",
        "Shortcut Dimension 1 Code", "Shortcut Dimension 2 Code",
        "Shortcut Dimension 3 Code", "Shortcut Dimension 4 Code", "Shortcut Dimension 5 Code",
    ]
    want = [c for c in want if c in cols]
    sel = ", ".join(f"[{c}]" for c in want)
    cur.execute(f"SELECT {sel} FROM [{pla}] WHERE [Document No_]=? ORDER BY [Line No_]", "ALCO26-0769")
    rows = cur.fetchall()
    print(f"Archive lines: {len(rows)}")
    from collections import Counter

    c2 = Counter()
    for r in rows:
        d = dict(zip(want, r))
        c2[d.get("Shortcut Dimension 2 Code") or ""] += 1
        if d.get("Amount") and float(d["Amount"]) != 0:
            print(d)
    print("Dim2 counts:", dict(c2))
    p21 = sum(1 for r in rows if str(dict(zip(want, r)).get("No_", "")).startswith("21-"))
    print(f"Lineas con recurso 21-*: {p21} de {len(rows)}")
    cn.close()


if __name__ == "__main__":
    main()