# -*- coding: utf-8 -*-
"""Patron de recursos en compras Ibiza venidas de Malla, y ficha completa del recurso."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
IBIZA = "Ibiza Publicidad, S_A_"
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
        timeout=90,
    )
    cur = cn.cursor()
    npro = f"Nº Proyecto${EXT}"
    ncon = f"Nº Contrato${EXT}"
    phe = f"{IBIZA}$Purchase Header${APP}$ext"
    ph = f"{IBIZA}$Purchase Header${APP}"
    print("=== PROYECTO COMPRA ===")
    cur.execute(f"SELECT * FROM {br(phe)} WHERE RTRIM([No_])='FBO26-01708'")
    cols = [d[0] for d in cur.description]
    row = cur.fetchone()
    for c, v in zip(cols, row):
        if v is None or str(v).strip() in ("", "0", "0E-20", "1753-01-01 00:00:00", "False"):
            continue
        if "timestamp" in c.lower() or c.startswith("$"):
            continue
        print(f"  {c.split('$')[0]} = {str(v).strip()}")

    print("\n=== COMPRAS IBIZA recientes con recurso MP o IB (registradas) ===")
    pil = f"{IBIZA}$Purch_ Inv_ Line${APP}"
    pih = f"{IBIZA}$Purch_ Inv_ Header${APP}"
    cur.execute(
        f"""
        SELECT TOP 20 RTRIM(h.[No_]), h.[Posting Date], RTRIM(h.[Vendor Invoice No_]),
               RTRIM(l.[No_]), RTRIM(l.[Description]), l.[Line Amount]
        FROM {br(pih)} h
        JOIN {br(pil)} l ON l.[Document No_]=h.[No_]
        WHERE l.[Type]=3 AND (RTRIM(l.[No_]) LIKE 'MP%' OR RTRIM(l.[No_]) LIKE 'IB%')
          AND h.[Posting Date] >= '2026-01-01'
        ORDER BY h.[Posting Date] DESC
        """
    )
    for r in cur.fetchall():
        print(" | ".join("" if v is None else str(v).strip() for v in r))

    print("\n=== COMPRAS BORRADOR IBIZA recurso 111080 o MP111080 ===")
    pl = f"{IBIZA}$Purchase Line${APP}"
    cur.execute(
        f"""
        SELECT RTRIM([Document No_]), [Document Type], RTRIM([No_]), RTRIM([Description]), [Line Amount]
        FROM {br(pl)}
        WHERE [Type]=3 AND (RTRIM([No_]) LIKE '%111080000019%' OR RTRIM([No_]) LIKE 'MP111080%')
        """
    )
    for r in cur.fetchall():
        print(" | ".join("" if v is None else str(v).strip() for v in r))

    print("\n=== CAMPOS DISTINTOS recurso local Ibiza vs IB en Malla ===")
    def dump(co, no):
        rt = f"{co}$Resource${APP}"
        rx = f"{co}$Resource${APP}$ext"
        cur.execute(f"SELECT * FROM {br(rt)} WHERE RTRIM([No_])=?", no)
        base = dict(zip([d[0] for d in cur.description], cur.fetchone()))
        cur.execute(f"SELECT * FROM {br(rx)} WHERE RTRIM([No_])=?", no)
        ext = dict(zip([d[0] for d in cur.description], cur.fetchone() or []))
        return base, ext

    b1, e1 = dump(IBIZA, "111080000019")
    b2, e2 = dump(MALLA, "IB111080000019")
    b3, e3 = dump(MALLA, "111080000019")
    skip = {"timestamp", "$systemId", "$systemCreatedAt", "$systemCreatedBy", "$systemModifiedAt", "$systemModifiedBy"}
    print("-- base Ibiza 111080000019 vs Malla IB111080000019 --")
    keys = [k for k in b1 if k in b2 and k not in skip and not k.startswith("$")]
    for k in keys:
        v1, v2 = b1[k], b2[k]
        s1 = "" if v1 is None else str(v1).strip()
        s2 = "" if v2 is None else str(v2).strip()
        if s1 != s2 and s1 not in ("0", "0E-20") or s2 not in ("0", "0E-20", s1):
            if s1 != s2:
                print(f"  {k}: IBIZA[{s1}] MALLA-IB[{s2}]")
    print("-- ext (solo con valor) --")
    for label, ext in (("IBIZA", e1), ("MALLA-IB", e2), ("MALLA-LOCAL", e3)):
        print(" ", label)
        for k, v in ext.items():
            if k in skip or k.startswith("$") or k in ("No_",):
                continue
            s = "" if v is None else str(v).strip()
            if s in ("", "0", "0E-20", "False", "1753-01-01 00:00:00"):
                continue
            print(f"    {k.split('$')[0]} = {s}")

    print("\n=== DEFAULT DIM Malla IB111080000019 e Ibiza 111080000019 ===")
    for co, no in ((MALLA, "IB111080000019"), (IBIZA, "111080000019"), (MALLA, "111080000019"), (MALLA, "IB111080000001")):
        t = f"{co}$Default Dimension${APP}"
        cur.execute(
            f"""
            SELECT '{co}', RTRIM([Dimension Code]), RTRIM([Dimension Value Code])
            FROM {br(t)} WHERE [Table ID]=156 AND RTRIM([No_])=?
            """,
            no,
        )
        rows = cur.fetchall()
        print(no, "dims", len(rows))
        for r in rows:
            print(" ", " | ".join(str(v).strip() for v in r))

    print("\n=== UOM ===")
    for co, no in ((MALLA, "IB111080000019"), (IBIZA, "111080000019")):
        t = f"{co}$Resource Unit of Measure${APP}"
        cur.execute(
            f"SELECT RTRIM([Code]), [Qty_ per Unit of Measure] FROM {br(t)} WHERE RTRIM([Resource No_])=?",
            no,
        )
        print(co, no, cur.fetchall())
    cn.close()


if __name__ == "__main__":
    main()
