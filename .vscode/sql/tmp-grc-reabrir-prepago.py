# -*- coding: utf-8 -*-
"""El borrador de prepago se borró, pero el contrato sigue marcado como ya facturado el 100%."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GRE = "Grepsa"
DOC = "GRC26-00735"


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
    si = f"{GRE}$Sales Invoice Header${APP}"
    six = f"{GRE}$Sales Invoice Header${APP}$ext"
    ncon = f"Nº Contrato${EXT}"
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(si)} h
        LEFT JOIN {br(six)} x ON x.[No_]=h.[No_]
        WHERE RTRIM(h.[Order No_])=? OR RTRIM(ISNULL(x.{br(ncon)},''))=?
        """,
        DOC, DOC,
    )
    posted = cur.fetchone()[0]
    print("facturas registradas", posted)
    if posted:
        raise SystemExit("hay facturas registradas, no se toca el prepago")

    sl = f"{GRE}$Sales Line${APP}"
    cur.execute(
        f"""
        UPDATE {br(sl)}
           SET [Prepmt_ Amt_ Inv_] = 0,
               [Prepmt_ Amount Inv_ Incl_ VAT] = 0,
               [Prepmt_ Amount Inv_ (LCY)] = 0,
               [Prepmt_ VAT Amount Inv_ (LCY)] = 0,
               [Prepmt Amt to Deduct] = 0
         WHERE [Document Type]=1 AND RTRIM([Document No_])=?
           AND [Prepmt Amt Deducted]=0
           AND [Prepmt_ Amt_ Inv_]<>0
        """,
        DOC,
    )
    print("lineas reabiertas", cur.rowcount)
    if cur.rowcount < 1:
        raise SystemExit("no había líneas que reabrir")

    cur.execute(
        f"""
        SELECT SUM([Prepmt_ Line Amount]), SUM([Prepmt_ Amt_ Inv_]), SUM([Prepmt Amt to Deduct])
        FROM {br(sl)}
        WHERE [Document Type]=1 AND RTRIM([Document No_])=? AND [Type]<>0
        """,
        DOC,
    )
    print("despues", cur.fetchone())
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
