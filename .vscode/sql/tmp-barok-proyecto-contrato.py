# -*- coding: utf-8 -*-
"""MPC26-01643 pasa a proyecto PR26-M2545 y recupera sus borradores."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
CTO = "MPC26-01643"
OTHER = "MPC26-01780"
OLD_JOB = "PR26-M2377"
NEW_JOB = "PR26-M2545"
DRAFTS = [f"ML2694{n:02d}" for n in range(20, 32)]
PURCH = [f"FBO26-{n:05d}" for n in range(5588, 5599)]


def load_env():
    env = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name):
    return "[" + name.replace("]", "]]") + "]"


def ph(n):
    return ",".join("?" for _ in range(n))


def abort(msg):
    raise SystemExit("ABORT: " + msg)


def main():
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=60, autocommit=False,
    )
    cur = cn.cursor()
    cto_col = f"Nº Contrato${EXT}"
    proy_col = f"Nº Proyecto${EXT}"
    creada = f"Creada su facturación${EXT}"
    sh = f"{MALLA}$Sales Header${APP}"
    she = f"{MALLA}$Sales Header${APP}$ext"
    sl = f"{MALLA}$Sales Line${APP}"
    phdr = f"{MALLA}$Purchase Header${APP}"
    phx = f"{MALLA}$Purchase Header${APP}$ext"
    prop = f"{MALLA}$Facturas Propuestas${EXT}"

    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), RTRIM(e.{br(proy_col)}), e.{br(creada)}
        FROM {br(sh)} h
        JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=1 AND RTRIM(h.[No_]) IN (?, ?)
        """,
        CTO, OTHER,
    )
    print("pedidos", cur.fetchall())

    cur.execute(
        f"""
        UPDATE {br(she)} SET {br(proy_col)} = ?
        WHERE [Document Type]=1 AND RTRIM([No_]) = ? AND RTRIM({br(proy_col)}) = ?
        """,
        NEW_JOB, CTO, OLD_JOB,
    )
    print("proyecto del contrato", cur.rowcount)
    if cur.rowcount != 1:
        abort(f"proyecto contrato {cur.rowcount}")

    cur.execute(
        f"""
        UPDATE {br(sl)} SET [Job No_] = ?
        WHERE [Document Type]=1 AND RTRIM([Document No_]) = ? AND RTRIM([Job No_]) = ?
        """,
        NEW_JOB, CTO, OLD_JOB,
    )
    print("lineas pedido", cur.rowcount)

    cur.execute(
        f"""
        UPDATE {br(sh)}
           SET [Your Reference] = REPLACE([Your Reference], ?, ?)
         WHERE [Document Type]=1 AND RTRIM([No_]) = ? AND [Your Reference] LIKE ?
        """,
        OLD_JOB, NEW_JOB, CTO, f"%{OLD_JOB}%",
    )
    print("referencia pedido", cur.rowcount)

    cur.execute(
        f"""
        UPDATE {br(she)} SET {br(cto_col)} = ?
        WHERE [Document Type]=2 AND RTRIM([No_]) IN ({ph(len(DRAFTS))})
          AND RTRIM({br(cto_col)}) = ? AND RTRIM({br(proy_col)}) = ?
        """,
        (CTO, *DRAFTS, OTHER, NEW_JOB),
    )
    print("borradores devueltos al contrato", cur.rowcount)
    if cur.rowcount != 12:
        abort(f"borradores {cur.rowcount}")

    cur.execute(
        f"""
        UPDATE {br(phx)} SET {br(cto_col)} = ?
        WHERE [Document Type]=2 AND RTRIM([No_]) IN ({ph(len(PURCH))})
          AND RTRIM({br(cto_col)}) = ? AND RTRIM({br(proy_col)}) = ?
        """,
        (CTO, *PURCH, OTHER, NEW_JOB),
    )
    print("compras devueltas al contrato", cur.rowcount)
    if cur.rowcount != 11:
        abort(f"compras {cur.rowcount}")

    cur.execute(
        f"""
        UPDATE {br(prop)} SET [No_ Borrador Factura] = ''
        WHERE RTRIM([No_ Contrato]) = ?
        """,
        OTHER,
    )
    print("propuestas del otro contrato limpiadas", cur.rowcount)

    cur.execute(
        f"""
        SELECT [No_ linea] FROM {br(prop)}
        WHERE RTRIM([No_ Contrato]) = ? ORDER BY [No_ linea]
        """,
        CTO,
    )
    lineas = [r[0] for r in cur.fetchall()]
    if len(lineas) != 12:
        abort(f"propuestas {CTO} = {len(lineas)}")
    for linea, draft in zip(lineas, DRAFTS):
        cur.execute(
            f"""
            UPDATE {br(prop)} SET [No_ Borrador Factura] = ?
            WHERE RTRIM([No_ Contrato]) = ? AND [No_ linea] = ?
            """,
            draft, CTO, linea,
        )

    cur.execute(
        f"""
        UPDATE {br(she)} SET {br(creada)} = 0
        WHERE [Document Type]=1 AND RTRIM([No_]) = ?
        """,
        OTHER,
    )

    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(she)}
        WHERE [Document Type]=2 AND RTRIM({br(cto_col)}) = ? AND RTRIM({br(proy_col)}) = ?
          AND RTRIM([No_]) IN ({ph(len(DRAFTS))})
        """,
        (CTO, NEW_JOB, *DRAFTS),
    )
    n = cur.fetchone()[0]
    print("visibles con filtro contrato+proyecto", n)
    if n != 12:
        abort("el filtro no devolvería las 12 facturas")
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
