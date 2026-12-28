# -*- coding: utf-8 -*-
"""Quita la entrega a cuenta GRV27-00080 y deja el contrato listo para la facturación prepago."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
GRE = "Grepsa"
DOC = "GRV27-00080"
ORDEN = "GRC26-00735"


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
        timeout=90, autocommit=False,
    )
    cur = cn.cursor()
    sh = f"{GRE}$Sales Header${APP}"
    sx = f"{GRE}$Sales Header${APP}$ext"
    sl = f"{GRE}$Sales Line${APP}"
    cur.execute(
        f"""
        SELECT RTRIM(h.[Posting No_]), RTRIM(h.[Last Posting No_]), RTRIM(h.[Posting Description]),
               x.{br('Factura prepago$' + EXT)}, x.{br('Prepago Nuevo$' + EXT)}
        FROM {br(sh)} h
        JOIN {br(sx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_])=?
        """,
        DOC,
    )
    row = cur.fetchone()
    if not row:
        raise SystemExit("no está el borrador")
    posting, last, desc, prepago, nuevo = row
    posting, last, desc = (str(posting or "").strip(), str(last or "").strip(), str(desc or "").strip())
    print("borrador", posting, last, desc, prepago, nuevo)
    if posting or last:
        raise SystemExit("tiene nº de registro")
    if not prepago or nuevo:
        raise SystemExit("no es la entrega a cuenta que hay que quitar")
    if "ENTREGA A CUENTA" not in desc:
        raise SystemExit("la descripción no es entrega a cuenta")

    cle = f"{GRE}$Cust_ Ledger Entry${APP}"
    cur.execute(f"SELECT COUNT(*) FROM {br(cle)} WHERE RTRIM([Document No_])=?", DOC)
    if cur.fetchone()[0]:
        raise SystemExit("tiene movimientos de cliente")

    cur.execute(
        """
        SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME LIKE ? OR TABLE_NAME LIKE ?
        """,
        f"{GRE}$Sales Line$%",
        f"{GRE}$Sales Header$%",
    )
    for (t,) in cur.fetchall():
        key = "[Document No_]" if "$Sales Line$" in t else "[No_]"
        cur.execute(
            f"DELETE FROM {br(t)} WHERE [Document Type]=2 AND RTRIM({key})=?",
            DOC,
        )
        print("borradas", t.split("$")[1], cur.rowcount)

    sc = f"{GRE}$Sales Comment Line${APP}"
    cur.execute(
        f"DELETE FROM {br(sc)} WHERE [Document Type]=2 AND RTRIM([No_])=?",
        DOC,
    )
    print("comentarios", cur.rowcount)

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
        ORDEN,
    )
    print("lineas reabiertas", cur.rowcount)
    if cur.rowcount < 1:
        raise SystemExit("no había líneas de prepago que reabrir")

    cur.execute(
        f"""
        UPDATE {br(sh)}
           SET [Status] = 1
         WHERE [Document Type]=1 AND RTRIM([No_])=? AND [Status]=3
        """,
        ORDEN,
    )
    print("contrato lanzado", cur.rowcount)
    if cur.rowcount != 1:
        raise SystemExit("el contrato no estaba pendiente de prepago")

    cur.execute(
        f"""
        SELECT h.[Status],
               x.{br('Creada facturación Prepago$' + EXT)},
               SUM(l.[Prepmt_ Line Amount]), SUM(l.[Prepmt_ Amt_ Inv_])
        FROM {br(sh)} h
        JOIN {br(sx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
        JOIN {br(sl)} l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
        WHERE h.[Document Type]=1 AND RTRIM(h.[No_])=?
        GROUP BY h.[Status], x.{br('Creada facturación Prepago$' + EXT)}
        """,
        ORDEN,
    )
    print("despues", cur.fetchone())
    cur.execute(
        f"SELECT COUNT(*) FROM {br(sh)} WHERE [Document Type]=2 AND RTRIM([No_])=?",
        DOC,
    )
    if cur.fetchone()[0]:
        raise SystemExit("el borrador sigue")
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
