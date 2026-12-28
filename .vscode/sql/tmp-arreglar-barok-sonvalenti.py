# -*- coding: utf-8 -*-
"""Pasa los borradores BAROK al contrato con reservas y quita el borrador de Son Valentí."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
MALLA = "Malla Publicidad"
GREPSA = "Grepsa"
BACKUP = Path(r"C:\Users\Andres\AppData\Local\Temp\barok-sonvalenti-arreglo.json")

OLD_CTO = "MPC26-01643"
NEW_CTO = "MPC26-01780"
OLD_JOB = "PR26-M2377"
NEW_JOB = "PR26-M2545"
DRAFTS = [f"ML2694{n:02d}" for n in range(20, 32)]  # ML269420..ML269431
PURCH = [f"FBO26-{n:05d}" for n in range(5588, 5599)]  # FBO26-05588..05598
SON_DRAFT = "GRV26-02768"
SON_CTO = "GRC26-00296"


def load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for raw in ENV.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


def br(name: str) -> str:
    return "[" + name.replace("]", "]]") + "]"


def ph(n: int) -> str:
    return ",".join("?" for _ in range(n))


def abort(msg: str) -> None:
    raise SystemExit("ABORT: " + msg)


def cols(cur, table: str) -> set[str]:
    cur.execute(
        """
        SELECT c.name FROM sys.columns c
        JOIN sys.tables t ON c.object_id = t.object_id
        WHERE t.name = ?
        """,
        table,
    )
    return {r[0] for r in cur.fetchall()}


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=120,
        autocommit=False,
    )
    cur = cn.cursor()
    cto_col = f"Nº Contrato${EXT}"
    proy_col = f"Nº Proyecto${EXT}"
    creada_col = f"Creada su facturación${EXT}"

    sh = f"{MALLA}$Sales Header${APP}"
    she = f"{MALLA}$Sales Header${APP}$ext"
    sl = f"{MALLA}$Sales Line${APP}"
    sle = f"{MALLA}$Sales Line${APP}$ext"

    print("BORRADORES", DRAFTS[0], "..", DRAFTS[-1], len(DRAFTS))
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), RTRIM(h.[Posting No_]), RTRIM(h.[Last Posting No_]),
               RTRIM(ISNULL(e.{br(cto_col)}, '')), RTRIM(ISNULL(e.{br(proy_col)}, '')),
               RTRIM(ISNULL(h.[Your Reference], ''))
        FROM {br(sh)} h
        JOIN {br(she)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_]) IN ({ph(len(DRAFTS))})
        ORDER BY h.[No_]
        """,
        tuple(DRAFTS),
    )
    headers = cur.fetchall()
    if len(headers) != 12:
        abort(f"cabeceras {len(headers)} != 12")
    for no, post, last, cto, proy, ref in headers:
        if (post or "").strip() or (last or "").strip():
            abort(f"{no} ya tiene nº de registro")
        if cto != OLD_CTO or proy != OLD_JOB:
            abort(f"{no} contrato/proyecto {cto}/{proy}")
        print(" ", no, "ref", ref)

    cur.execute(
        f"""
        SELECT RTRIM([Job No_]), COUNT(*)
        FROM {br(sl)}
        WHERE [Document Type]=2 AND RTRIM([Document No_]) IN ({ph(len(DRAFTS))})
        GROUP BY RTRIM([Job No_])
        """,
        tuple(DRAFTS),
    )
    for job, n in cur.fetchall():
        print(f"  lineas proyecto '{job}' = {n}")
        if job not in ("", OLD_JOB):
            abort(f"linea con proyecto inesperado {job}")

    phdr = f"{MALLA}$Purchase Header${APP}"
    phx = f"{MALLA}$Purchase Header${APP}$ext"
    pln = f"{MALLA}$Purchase Line${APP}"
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_]), RTRIM(h.[Posting No_]), RTRIM(ISNULL(e.{br(cto_col)}, '')),
               RTRIM(ISNULL(e.{br(proy_col)}, ''))
        FROM {br(phdr)} h
        JOIN {br(phx)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_]) IN ({ph(len(PURCH))})
        ORDER BY h.[No_]
        """,
        tuple(PURCH),
    )
    buys = cur.fetchall()
    if len(buys) != 11:
        abort(f"compras {len(buys)} != 11")
    for no, post, cto, proy in buys:
        if (post or "").strip():
            abort(f"compra {no} registrada")
        if cto != OLD_CTO or proy != OLD_JOB:
            abort(f"compra {no} {cto}/{proy}")
    cur.execute(
        f"""
        SELECT RTRIM(h.[No_])
        FROM {br(phdr)} h
        JOIN {br(phx)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE RTRIM(e.{br(cto_col)}) IN (?, ?)
          AND RTRIM(h.[No_]) NOT IN ({ph(len(PURCH))})
        """,
        (OLD_CTO, NEW_CTO, *PURCH),
    )
    extra = [r[0] for r in cur.fetchall()]
    if extra:
        abort(f"compras adicionales del contrato: {extra}")

    # --- reasignar borradores al contrato nuevo ---
    cur.execute(
        f"""
        UPDATE {br(she)}
           SET {br(cto_col)} = ?, {br(proy_col)} = ?
         WHERE [Document Type]=2 AND RTRIM([No_]) IN ({ph(len(DRAFTS))})
        """,
        (NEW_CTO, NEW_JOB, *DRAFTS),
    )
    print("cab ext actualizadas", cur.rowcount)
    if cur.rowcount != 12:
        abort(f"cab ext {cur.rowcount}")

    cur.execute(
        f"""
        UPDATE {br(sh)}
           SET [Your Reference] = REPLACE([Your Reference], ?, ?)
         WHERE [Document Type]=2 AND RTRIM([No_]) IN ({ph(len(DRAFTS))})
           AND [Your Reference] LIKE ?
        """,
        (OLD_JOB, NEW_JOB, *DRAFTS, f"%{OLD_JOB}%"),
    )
    print("your reference", cur.rowcount)

    cur.execute(
        f"""
        UPDATE {br(sl)}
           SET [Job No_] = ?
         WHERE [Document Type]=2 AND RTRIM([Document No_]) IN ({ph(len(DRAFTS))})
           AND RTRIM([Job No_]) = ?
        """,
        (NEW_JOB, *DRAFTS, OLD_JOB),
    )
    print("lineas job", cur.rowcount)
    if cur.rowcount < 12:
        abort(f"lineas actualizadas {cur.rowcount}")

    cur.execute(
        f"""
        UPDATE {br(phx)}
           SET {br(cto_col)} = ?, {br(proy_col)} = ?
         WHERE [Document Type]=2 AND RTRIM([No_]) IN ({ph(len(PURCH))})
        """,
        (NEW_CTO, NEW_JOB, *PURCH),
    )
    print("compras cab", cur.rowcount)
    if cur.rowcount != 11:
        abort(f"compras cab {cur.rowcount}")
    cur.execute(
        f"""
        UPDATE {br(pln)}
           SET [Job No_] = ?
         WHERE [Document Type]=2 AND RTRIM([Document No_]) IN ({ph(len(PURCH))})
           AND RTRIM([Job No_]) = ?
        """,
        (NEW_JOB, *PURCH, OLD_JOB),
    )
    print("compras lineas", cur.rowcount)
    if cur.rowcount != 55:
        abort(f"compras lineas {cur.rowcount}, se esperaban 55")

    # el pedido anulado (proyecto nulo) no debe salir en una contabilización
    sl_cols = cols(cur, sl)
    ship_cols = [c for c in ("Qty_ to Invoice", "Qty_ to Invoice (Base)", "Qty_ to Ship", "Qty_ to Ship (Base)") if c in sl_cols]
    sets = ", ".join(f"{br(c)} = 0" for c in ship_cols)
    filtro = " OR ".join(f"{br(c)} <> 0" for c in ship_cols)
    cur.execute(
        f"""
        UPDATE {br(sl)}
           SET {sets}
         WHERE [Document Type]=1 AND RTRIM([Document No_]) = ?
           AND ({filtro})
        """,
        OLD_CTO,
    )
    print("pedido viejo qty a facturar a cero, lineas", cur.rowcount)

    cur.execute(
        f"""
        UPDATE {br(she)}
           SET {br(creada_col)} = 1
         WHERE [Document Type]=1 AND RTRIM([No_]) = ?
        """,
        NEW_CTO,
    )
    print("creada facturacion en", NEW_CTO, cur.rowcount)

    # propuestas del contrato nuevo -> nº de borrador, por fecha
    prop = f"{MALLA}$Facturas Propuestas${EXT}"
    cur.execute(
        f"""
        SELECT [No_ linea], [Fecha Factura], RTRIM([No_ Borrador Factura])
        FROM {br(prop)}
        WHERE RTRIM([No_ Contrato]) = ?
        ORDER BY [No_ linea]
        """,
        NEW_CTO,
    )
    props = cur.fetchall()
    if len(props) != 12:
        abort(f"propuestas {NEW_CTO} = {len(props)}")
    for (linea, fecha, actual), draft in zip(props, DRAFTS):
        if (actual or "") not in ("", draft):
            abort(f"propuesta {linea} ya apunta a {actual}")
        cur.execute(
            f"""
            UPDATE {br(prop)}
               SET [No_ Borrador Factura] = ?
             WHERE RTRIM([No_ Contrato]) = ? AND [No_ linea] = ?
            """,
            draft, NEW_CTO, linea,
        )
        print(" propuesta", linea, str(fecha)[:10], "->", draft)

    # --- Son Valentí: borrar borrador y dejar el pedido sin cantidad a facturar ---
    gsh = f"{GREPSA}$Sales Header${APP}"
    gshe = f"{GREPSA}$Sales Header${APP}$ext"
    gsl = f"{GREPSA}$Sales Line${APP}"
    gsle = f"{GREPSA}$Sales Line${APP}$ext"
    cur.execute(
        f"""
        SELECT RTRIM(h.[Posting No_]), RTRIM(h.[Last Posting No_]),
               RTRIM(ISNULL(e.{br(cto_col)}, '')), RTRIM(ISNULL(e.{br(proy_col)}, '')),
               (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2))) FROM {br(gsl)} l
                 WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
        FROM {br(gsh)} h
        JOIN {br(gshe)} e ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
        WHERE h.[Document Type]=2 AND RTRIM(h.[No_]) = ?
        """,
        SON_DRAFT,
    )
    son = cur.fetchone()
    if not son:
        abort("no está el borrador de Son Valentí")
    if (son[0] or "").strip() or (son[1] or "").strip():
        abort("el borrador de Son Valentí ya está registrado")
    if son[2] != SON_CTO:
        abort(f"contrato del borrador {son[2]}")
    print("Son Valenti", SON_DRAFT, "importe", son[4], "proyecto", son[3])

    for company, docs, tables in (
        (MALLA, DRAFTS, ("Cust_ Ledger Entry", "G_L Entry", "VAT Entry")),
        (GREPSA, [SON_DRAFT], ("Cust_ Ledger Entry", "G_L Entry", "VAT Entry")),
    ):
        for tbl in tables:
            tname = f"{company}${tbl}${APP}"
            cur.execute(
                f"SELECT COUNT(*) FROM {br(tname)} WHERE RTRIM([Document No_]) IN ({ph(len(docs))})",
                tuple(docs),
            )
            n = cur.fetchone()[0]
            if n:
                abort(f"{tname} tiene {n} movimientos")

    gship = [c for c in ("Qty_ to Invoice", "Qty_ to Invoice (Base)", "Qty_ to Ship", "Qty_ to Ship (Base)") if c in cols(cur, gsl)]
    sets = ", ".join(f"{br(c)} = 0" for c in gship)
    cur.execute(
        f"""
        UPDATE {br(gsl)}
           SET {sets}
         WHERE [Document Type]=1 AND RTRIM([Document No_]) = ?
        """,
        SON_CTO,
    )
    print("pedido Son Valenti qty a cero, lineas", cur.rowcount)

    for t, key in (
        (gsle, "Document No_"),
        (gsl, "Document No_"),
        (gshe, "No_"),
        (gsh, "No_"),
    ):
        extra = " AND [Document Type]=2" if "Document Type" in cols(cur, t) else ""
        cur.execute(
            f"DELETE FROM {br(t)} WHERE RTRIM({br(key)}) = ?{extra}",
            SON_DRAFT,
        )
        print("DELETE", cur.rowcount, t)

    # verificación
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(she)}
        WHERE [Document Type]=2 AND RTRIM({br(cto_col)}) = ? AND RTRIM({br(proy_col)}) = ?
          AND RTRIM([No_]) IN ({ph(len(DRAFTS))})
        """,
        (NEW_CTO, NEW_JOB, *DRAFTS),
    )
    if cur.fetchone()[0] != 12:
        abort("los borradores no han quedado en el contrato nuevo")
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(sl)}
        WHERE [Document Type]=2 AND RTRIM([Document No_]) IN ({ph(len(DRAFTS))})
          AND RTRIM([Job No_]) = ?
        """,
        tuple(DRAFTS) + (OLD_JOB,),
    )
    if cur.fetchone()[0]:
        abort("quedan lineas en el proyecto viejo")
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(phx)}
        WHERE [Document Type]=2 AND RTRIM({br(cto_col)}) = ? AND RTRIM({br(proy_col)}) = ?
          AND RTRIM([No_]) IN ({ph(len(PURCH))})
        """,
        (NEW_CTO, NEW_JOB, *PURCH),
    )
    if cur.fetchone()[0] != 11:
        abort("las compras no han quedado en el contrato nuevo")
    cur.execute(
        f"""
        SELECT COUNT(*) FROM {br(sl)}
        WHERE [Document Type]=1 AND RTRIM([Document No_]) = ? AND [Qty_ to Invoice] <> 0
        """,
        OLD_CTO,
    )
    if cur.fetchone()[0]:
        abort("el pedido viejo sigue con cantidad a facturar")
    cur.execute(
        f"SELECT COUNT(*) FROM {br(gsh)} WHERE [Document Type]=2 AND RTRIM([No_]) = ?",
        SON_DRAFT,
    )
    if cur.fetchone()[0]:
        abort("el borrador de Son Valentí sigue existiendo")

    BACKUP.write_text(
        json.dumps(
            {
                "when": datetime.now().isoformat(timespec="seconds"),
                "drafts_moved": DRAFTS,
                "from": {"contract": OLD_CTO, "job": OLD_JOB},
                "to": {"contract": NEW_CTO, "job": NEW_JOB},
                "deleted": SON_DRAFT,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    cn.commit()
    print("COMMIT ok")
    cn.close()


if __name__ == "__main__":
    main()
