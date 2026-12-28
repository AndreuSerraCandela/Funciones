# -*- coding: utf-8 -*-
"""Solo lectura: contratos intragrupo MPC26-01595 y MHC26-00384."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"
CONTRATOS = ("MPC26-01595", "MHC26-00384")
DOC = {0: "Quote", 1: "Order", 2: "Invoice", 3: "CrMemo", 4: "Blanket", 5: "Return"}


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


def pick(names: set[str], *cands: str) -> str | None:
    for c in cands:
        if c in names:
            return c
    return None


def companies(cur, suffix: str) -> list[str]:
    cur.execute(
        "SELECT t.name FROM sys.tables t WHERE t.name LIKE ?",
        f"%${suffix}${APP}",
    )
    out = []
    for (name,) in cur.fetchall():
        if name.endswith(f"${suffix}${APP}"):
            out.append(name[: -(len(suffix) + len(APP) + 2)])
    return sorted(out)


def main() -> None:
    e = load_env()
    cn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={e['SQL_SERVER']};DATABASE={e['SQL_DATABASE']};"
        f"UID={e['SQL_USER']};PWD={e['SQL_PASSWORD']};TrustServerCertificate=yes;",
        timeout=180,
    )
    cur = cn.cursor()
    sales_cos = companies(cur, "Sales Header")
    purch_cos = companies(cur, "Purchase Header")
    print("EMPRESAS VENTA:", " | ".join(sales_cos))
    print("EMPRESAS COMPRA:", " | ".join(purch_cos))

    col_cto = f"Nº Contrato${EXT}"
    col_proy = f"Nº Proyecto${EXT}"

    for cto in CONTRATOS:
        print("\n" + "=" * 90)
        print("CONTRATO", cto)
        for co in sales_cos:
            hdr = f"{co}$Sales Header${APP}"
            ext = f"{co}$Sales Header${APP}$ext"
            line = f"{co}$Sales Line${APP}"
            ec = cols(cur, ext)
            if col_cto not in ec:
                continue
            # headers: el propio contrato (pedido) o documentos que lo referencian
            cur.execute(
                f"""
                SELECT h.[Document Type], RTRIM(h.[No_]),
                       RTRIM(h.[Sell-to Customer No_]), RTRIM(h.[Sell-to Customer Name]),
                       h.[Posting Date], h.[Document Date],
                       RTRIM(ISNULL(h.[External Document No_], '')),
                       RTRIM(ISNULL(e.{br(col_cto)}, '')),
                       RTRIM(ISNULL(e.{br(col_proy)}, ''))
                FROM {br(hdr)} h
                LEFT JOIN {br(ext)} e
                  ON e.[Document Type] = h.[Document Type] AND e.[No_] = h.[No_]
                WHERE RTRIM(h.[No_]) = ? OR RTRIM(ISNULL(e.{br(col_cto)}, '')) = ?
                ORDER BY h.[Document Type], h.[No_]
                """,
                cto,
                cto,
            )
            rows = cur.fetchall()
            if not rows:
                continue
            print(f"\n-- VENTA {co} ({len(rows)} docs) --")
            print("Tipo|No|Cliente|Nombre|Posting|DocDate|ExtDoc|Contrato|Proyecto")
            for r in rows:
                tipo = DOC.get(r[0], str(r[0]))
                print(
                    f"{tipo}|{r[1]}|{r[2]}|{r[3]}|{r[4]}|{r[5]}|{r[6]}|{r[7]}|{r[8]}"
                )
            # importes por documento
            cur.execute(
                f"""
                SELECT h.[Document Type], RTRIM(h.[No_]),
                       COUNT(l.[Line No_]) AS Lineas,
                       SUM(CAST(l.[Line Amount] AS decimal(18,2))) AS LineAmount,
                       SUM(CAST(l.[Amount] AS decimal(18,2))) AS Amount,
                       SUM(CAST(l.[Amount Including VAT] AS decimal(18,2))) AS AmtVAT
                FROM {br(hdr)} h
                LEFT JOIN {br(ext)} e
                  ON e.[Document Type] = h.[Document Type] AND e.[No_] = h.[No_]
                LEFT JOIN {br(line)} l
                  ON l.[Document Type] = h.[Document Type] AND l.[Document No_] = h.[No_]
                WHERE RTRIM(h.[No_]) = ? OR RTRIM(ISNULL(e.{br(col_cto)}, '')) = ?
                GROUP BY h.[Document Type], h.[No_]
                ORDER BY h.[Document Type], h.[No_]
                """,
                cto,
                cto,
            )
            print("IMPORTES Tipo|No|Lineas|LineAmount|Amount|AmtVAT")
            for r in cur.fetchall():
                print(f"{DOC.get(r[0], r[0])}|{r[1]}|{r[2]}|{r[3]}|{r[4]}|{r[5]}")

        # facturas/abonos registrados
        for kind, tbl in (
            ("SIH", "Sales Invoice Header"),
            ("SCMH", "Sales Cr_Memo Header"),
        ):
            for co in companies(cur, tbl):
                hdr = f"{co}${tbl}${APP}"
                ext = f"{co}${tbl}${APP}$ext"
                line_tbl = {
                    "Sales Invoice Header": "Sales Invoice Line",
                    "Sales Cr_Memo Header": "Sales Cr_Memo Line",
                }[tbl]
                line = f"{co}${line_tbl}${APP}"
                ec = cols(cur, ext)
                if col_cto not in ec:
                    continue
                cur.execute(
                    f"""
                    SELECT RTRIM(h.[No_]), h.[Posting Date],
                           RTRIM(h.[Sell-to Customer No_]), RTRIM(h.[Sell-to Customer Name]),
                           RTRIM(ISNULL(e.{br(col_cto)}, '')),
                           RTRIM(ISNULL(e.{br(col_proy)}, '')),
                           (SELECT SUM(CAST(l.[Amount] AS decimal(18,2)))
                              FROM {br(line)} l WHERE l.[Document No_] = h.[No_])
                    FROM {br(hdr)} h
                    LEFT JOIN {br(ext)} e ON e.[No_] = h.[No_]
                    WHERE RTRIM(ISNULL(e.{br(col_cto)}, '')) = ?
                    ORDER BY h.[No_]
                    """,
                    cto,
                )
                rows = cur.fetchall()
                if rows:
                    print(f"\n-- REGISTRADO {kind} {co} ({len(rows)}) --")
                    for r in rows:
                        print("|".join("" if v is None else str(v).strip() for v in r))

        # compras en todas las empresas: cabecera por Nº Contrato o Nº Contrato Venta o External Document
        print("\n-- COMPRAS --")
        for co in purch_cos:
            hdr = f"{co}$Purchase Header${APP}"
            ext = f"{co}$Purchase Header${APP}$ext"
            line = f"{co}$Purchase Line${APP}"
            ec = cols(cur, ext)
            hc = cols(cur, hdr)
            cto_col = pick(ec, f"Nº Contrato${EXT}", f"Nº Contrato Venta${EXT}")
            # puede haber ambos
            cto_cols = [c for c in (f"Nº Contrato${EXT}", f"Nº Contrato Venta${EXT}") if c in ec]
            if not cto_cols:
                continue
            where = " OR ".join(
                f"RTRIM(ISNULL(e.{br(c)}, '')) = ?" for c in cto_cols
            )
            ext_doc = "RTRIM(ISNULL(h.[Vendor Invoice No_], ''))" if "Vendor Invoice No_" in hc else "''"
            your_ref = "RTRIM(ISNULL(h.[Your Reference], ''))" if "Your Reference" in hc else "''"
            cur.execute(
                f"""
                SELECT h.[Document Type], RTRIM(h.[No_]),
                       RTRIM(h.[Buy-from Vendor No_]), RTRIM(h.[Buy-from Vendor Name]),
                       h.[Posting Date],
                       {ext_doc},
                       {your_ref},
                       {", ".join(f"RTRIM(ISNULL(e.{br(c)}, ''))" for c in cto_cols)},
                       (SELECT SUM(CAST(l.[Line Amount] AS decimal(18,2)))
                          FROM {br(line)} l
                         WHERE l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_])
                FROM {br(hdr)} h
                INNER JOIN {br(ext)} e
                  ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
                WHERE {where}
                ORDER BY h.[Document Type], h.[No_]
                """,
                *([cto] * len(cto_cols)),
            )
            rows = cur.fetchall()
            if rows:
                print(f"  COMPRA ABIERTA {co} ({len(rows)})")
                for r in rows:
                    tipo = DOC.get(r[0], str(r[0]))
                    print("   ", tipo, "|".join("" if v is None else str(v).strip() for v in r[1:]))

        for kind, tbl, line_tbl in (
            ("PIH", "Purch_ Inv_ Header", "Purch_ Inv_ Line"),
            ("PCMH", "Purch_ Cr_ Memo Hdr_", "Purch_ Cr_ Memo Line"),
        ):
            for co in companies(cur, tbl):
                hdr = f"{co}${tbl}${APP}"
                ext = f"{co}${tbl}${APP}$ext"
                line = f"{co}${line_tbl}${APP}"
                ec = cols(cur, ext)
                cto_cols = [c for c in (f"Nº Contrato${EXT}", f"Nº Contrato Venta${EXT}") if c in ec]
                if not cto_cols:
                    continue
                where = " OR ".join(
                    f"RTRIM(ISNULL(e.{br(c)}, '')) = ?" for c in cto_cols
                )
                cur.execute(
                    f"""
                    SELECT RTRIM(h.[No_]), h.[Posting Date],
                           RTRIM(h.[Buy-from Vendor No_]), RTRIM(h.[Buy-from Vendor Name]),
                           {", ".join(f"RTRIM(ISNULL(e.{br(c)}, ''))" for c in cto_cols)},
                           (SELECT SUM(CAST(l.[Amount] AS decimal(18,2)))
                              FROM {br(line)} l WHERE l.[Document No_]=h.[No_])
                    FROM {br(hdr)} h
                    INNER JOIN {br(ext)} e ON e.[No_]=h.[No_]
                    WHERE {where}
                    ORDER BY h.[No_]
                    """,
                    *([cto] * len(cto_cols)),
                )
                rows = cur.fetchall()
                if rows:
                    print(f"  COMPRA REG {kind} {co} ({len(rows)})")
                    for r in rows:
                        print("   ", "|".join("" if v is None else str(v).strip() for v in r))

    cn.close()


if __name__ == "__main__":
    main()
