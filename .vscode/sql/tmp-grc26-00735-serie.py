# -*- coding: utf-8 -*-
"""Contrato GRC26-00735 y series de borradores de Menorca."""
from pathlib import Path
import pyodbc

ENV = Path(r"C:\Users\Andres\Source\Bc\Funciones\.vscode\db.local.env")
APP = "437dbf0e-84ff-417a-965d-ed2bb9650972"
EXT = "7a7d3479-e693-4f3d-8336-aac424523182"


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
    cur.execute(
        """
        SELECT TABLE_SCHEMA, TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME LIKE '%$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972'
          AND TABLE_NAME NOT LIKE '%$ext'
        """
    )
    companies = []
    for schema, name in cur.fetchall():
        company = name.split("$Sales Header$")[0]
        companies.append(company)
    print("EMPRESAS", len(companies))

    npro = f"Nº Proyecto${EXT}"
    for co in companies:
        sh = f"{co}$Sales Header${APP}"
        shx = f"{co}$Sales Header${APP}$ext"
        cur.execute(
            f"""
            SELECT '{co}', h.[Document Type], RTRIM(h.[No_]), RTRIM(h.[Sell-to Customer Name]),
                   RTRIM(ISNULL(x.{br(npro)}, ''))
            FROM {br(sh)} h
            LEFT JOIN {br(shx)} x ON x.[Document Type]=h.[Document Type] AND x.[No_]=h.[No_]
            WHERE RTRIM(h.[No_])='GRC26-00735'
            """
        )
        for r in cur.fetchall():
            print("CONTRATO", " | ".join("" if v is None else str(v).strip() for v in r))
    cn.close()


if __name__ == "__main__":
    main()
