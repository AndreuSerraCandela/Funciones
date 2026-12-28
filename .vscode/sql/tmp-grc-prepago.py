# -*- coding: utf-8 -*-
"""Estado de prepago del contrato GRC26-00735."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GRE = "Grepsa"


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
    sh = f"{GRE}$Sales Header${APP}"
    shx = f"{GRE}$Sales Header${APP}$ext"
    sl = f"{GRE}$Sales Line${APP}"
    cur.execute(f"SELECT * FROM {br(sh)} WHERE RTRIM([No_])='GRC26-00735' AND [Document Type]=1")
    row = cur.fetchone()
    cols = [d[0] for d in cur.description]
    print("=== CABECERA (campos prepago / serie) ===")
    for c, v in zip(cols, row):
        name = c.split("$")[0]
        if any(k in name.lower() for k in ("prep", "prepay", "status", "posting date", "document date", "compress", "payment")):
            s = "" if v is None else str(v).strip()
            if s not in ("", "0", "0E-20", "False", "1753-01-01 00:00:00"):
                print(f"  {name} = {s}")
    cur.execute(f"SELECT * FROM {br(shx)} WHERE RTRIM([No_])='GRC26-00735' AND [Document Type]=1")
    row = cur.fetchone()
    cols = [d[0] for d in cur.description]
    print("=== EXT ===")
    for c, v in zip(cols, row):
        name = c.split("$")[0]
        if any(k in name.lower() for k in ("prep", "prepay", "factura", "termino", "cuenta", "estado", "factur")):
            s = "" if v is None else str(v).strip()
            if s not in ("", "0", "0E-20", "False", "1753-01-01 00:00:00"):
                print(f"  {name} = {s}")

    cur.execute(
        f"""
        SELECT
          SUM(CASE WHEN [Type]<>0 THEN 1 ELSE 0 END),
          SUM(CASE WHEN [Prepmt_ Line Amount]<>0 THEN 1 ELSE 0 END),
          SUM([Prepmt_ Line Amount]),
          SUM([Prepmt_ Amt_ Inv_]),
          SUM(CASE WHEN [Prepayment %]<>0 THEN 1 ELSE 0 END),
          MAX([Prepayment %]),
          SUM([Line Amount])
        FROM {br(sl)}
        WHERE RTRIM([Document No_])='GRC26-00735' AND [Document Type]=1
        """
    )
    print("LINEAS tipo<>0, con prepmt amt, suma prepmt, suma inv, con %, max %, suma line amount")
    print(cur.fetchone())

    cur.execute(
        f"""
        SELECT TOP 8 [Line No_], RTRIM([No_]), [Quantity], [Line Amount], [Prepayment %],
               [Prepmt_ Line Amount], [Prepmt_ Amt_ Inv_], [Prepmt_ Amt_ Incl_ VAT]
        FROM {br(sl)}
        WHERE RTRIM([Document No_])='GRC26-00735' AND [Document Type]=1 AND [Type]<>0
        ORDER BY [Line No_]
        """
    )
    print("MUESTRA")
    for r in cur.fetchall():
        print(" ", " | ".join("" if v is None else str(v).strip() for v in r))

    # queda algún borrador del contrato
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), h.[Document Type]
        FROM {br(sh)} h
        JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE RTRIM(x.[Nº Contrato${EXT}])='GRC26-00735' AND h.[Document Type]=2
        """
    )
    print("BORRADORES", cur.fetchall())
    cn.close()


if __name__ == "__main__":
    main()
