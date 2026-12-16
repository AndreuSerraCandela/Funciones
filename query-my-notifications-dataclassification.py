"""Solo lectura: notificaciones BC relacionadas con clasificación de datos (usuario comercial)."""
from __future__ import annotations

import sys
from pathlib import Path

AGENTEBC = Path(r"C:\Users\Andres\Source\Python\AgenteBc")
sys.path.insert(0, str(AGENTEBC / "src"))

from agentebc.config import Settings  # noqa: E402
from agentebc.sql_reader import SqlReadOnlyClient  # noqa: E402

USER_FILTER = "%RAFAEL%"
COMPANY_TABLE = "Malla Publicidad$My Notifications$437dbf0e-84ff-417a-965d-ed2bb9650972"


def main() -> None:
    settings = Settings.load_fresh(AGENTEBC / "db.local.env")
    client = SqlReadOnlyClient(settings.sql_connection_string)

    tables = client.query(
        """
        SELECT TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME LIKE '%My Notification%'
          AND TABLE_NAME NOT LIKE '%VSIFT%'
          AND TABLE_NAME NOT LIKE '%ext%'
        ORDER BY TABLE_NAME
        """,
        max_rows=30,
    )
    print("=== Tablas My Notifications ===")
    for t in tables:
        print(t["TABLE_NAME"])

    print("\n=== Columnas (Malla Publicidad) ===")
    mp_cols = client.query(
        """
        SELECT COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_NAME = ?
        ORDER BY ORDINAL_POSITION
        """,
        (COMPANY_TABLE,),
        max_rows=80,
    )
    print([c["COLUMN_NAME"] for c in mp_cols])

    if not tables:
        return

    # Campos típicos: User ID, Message, Link Target Page, Created Date-Time
    for t in tables:
        name = t["TABLE_NAME"]
        cols = client.query(
            """
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_NAME = ?
            ORDER BY ORDINAL_POSITION
            """,
            (name,),
            max_rows=80,
        )
        col_names = [c["COLUMN_NAME"] for c in cols]
        if "User ID" not in col_names or "Message" not in col_names:
            continue

        link_col = next(
            (c for c in col_names if "Link" in c or "Page" in c or "Target" in c),
            None,
        )
        sel = (
            f"SELECT TOP 30 [User ID], [Message], [Created Date-Time]"
            + (f", [{link_col}]" if link_col else "")
            + f" FROM [dbo].[{name}]"
            + " WHERE [User ID] LIKE ?"
            + " ORDER BY [Created Date-Time] DESC"
        )
        try:
            rows = client.query(sel, (USER_FILTER,), max_rows=30)
        except Exception as exc:  # noqa: BLE001
            print(f"\n--- {name}: error {exc}")
            continue
        if not rows:
            continue
        print(f"\n=== {name} (User ID LIKE {USER_FILTER}) ===")
        for row in rows:
            print(row)

    # Usuarios con RAFAEL en la BD (Security User / User table)
    for pat in ("%RAFAEL%", "%SIRIA%"):
        try:
            users = client.query(
                """
                SELECT TOP 10 [User Name], [Full Name], [State]
                FROM [dbo].[User$437dbf0e-84ff-417a-965d-ed2bb9650972]
                WHERE [User Name] LIKE ? OR [Full Name] LIKE ?
                """,
                (pat, pat),
                max_rows=10,
            )
            if users:
                print(f"\n=== User table LIKE {pat} ===")
                for u in users:
                    print(u)
        except Exception as exc:  # noqa: BLE001
            print(f"User lookup: {exc}")

    # Notificaciones de clasificación de datos (cualquier usuario, muestra recientes)
    keywords = (
        "%clasif%",
        "%classif%",
        "%atención%",
        "%atencion%",
        "%attention%",
        "%GDPR%",
        "%tareas%",
        "%tasks%",
    )
    for t in tables:
        name = t["TABLE_NAME"]
        for kw in keywords:
            try:
                rows = client.query(
                    f"""
                    SELECT TOP 15 [User ID], [Message], [Created Date-Time]
                    FROM [dbo].[{name}]
                    WHERE [Message] LIKE ?
                    ORDER BY [Created Date-Time] DESC
                    """,
                    (kw,),
                    max_rows=15,
                )
            except Exception:
                continue
            if rows:
                print(f"\n=== {name} Message LIKE {kw} ===")
                for row in rows:
                    print(row)


def count_unclassified() -> None:
    settings = Settings.load_fresh(AGENTEBC / "db.local.env")
    client = SqlReadOnlyClient(settings.sql_connection_string)
    ds_tables = client.query(
        """
        SELECT TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME LIKE '%Data Sensitivity%'
          AND TABLE_NAME NOT LIKE '%VSIFT%'
        ORDER BY TABLE_NAME
        """,
        max_rows=30,
    )
    print("\n=== Campos Unclassified por empresa (Data Sensitivity) ===")
    for t in ds_tables:
        name = t["TABLE_NAME"]
        try:
            rows = client.query(
                f"""
                SELECT [Company Name], COUNT(*) AS Cnt
                FROM [dbo].[{name}]
                WHERE [Data Sensitivity] = 0
                GROUP BY [Company Name]
                ORDER BY Cnt DESC
                """,
                max_rows=30,
            )
        except Exception as exc:  # noqa: BLE001
            print(name, exc)
            continue
        if rows:
            print(f"\n{name}:")
            for r in rows:
                print(r)

    user_tables = client.query(
        """
        SELECT TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME LIKE '%User$437dbf0e%'
          AND TABLE_NAME NOT LIKE '%VSIFT%'
        ORDER BY TABLE_NAME
        """,
        max_rows=20,
    )
    print("\n=== Tablas User ===")
    for u in user_tables:
        print(u["TABLE_NAME"])
    ut = next((u["TABLE_NAME"] for u in user_tables if u["TABLE_NAME"].startswith("User$")), None)
    if ut:
        users = client.query(
            f"""
            SELECT TOP 10 [User Name], [Full Name], [State]
            FROM [dbo].[{ut}]
            WHERE [User Name] LIKE ? OR [Full Name] LIKE ?
            """,
            ("%RAFAEL%", "%SIRIA%"),
            max_rows=10,
        )
        print("\n=== Usuario Rafael ===")
        for u in users:
            print(u)

    # My Notifications: defaults de clasificación (enabled)
    tbl = COMPANY_TABLE
    guids = (
        "23593a8e-947b-4b09-8382-36a8aaf89e01",
        "3bce2004-361a-4e7f-9ae6-2df91f29a195",
        "fe7fc3ad-2382-4cbd-93f8-79bcd5b538ae",
    )
    print("\n=== My Notifications (clasificación datos, Malla Publicidad) ===")
    for gid in guids:
        rows = client.query(
            f"""
            SELECT [User Id], [Name], [Description], [Enabled]
            FROM [dbo].[{tbl}]
            WHERE [Notification Id] = ?
            """,
            (gid,),
            max_rows=200,
        )
        if rows:
            print(f"\nNotification {gid}: {len(rows)} filas")
            enabled = sum(1 for r in rows if r.get("Enabled"))
            print(f"  Enabled: {enabled}, Disabled: {len(rows)-enabled}")


def find_rafael_permissions() -> None:
    settings = Settings.load_fresh(AGENTEBC / "db.local.env")
    client = SqlReadOnlyClient(settings.sql_connection_string)
    ut = client.query(
        """
        SELECT TABLE_NAME
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_NAME = 'User$437dbf0e-84ff-417a-965d-ed2bb9650972'
        """,
        max_rows=5,
    )
    print("\n=== User (tenant) ===", ut)
    if not ut:
        return
    un = ut[0]["TABLE_NAME"]
    users = client.query(
        f"""
        SELECT [User Security ID], [User Name], [Full Name], [State]
        FROM [dbo].[{un}]
        WHERE [User Name] LIKE ? OR [Full Name] LIKE ?
        """,
        ("%RAFAEL%", "%SIRIA%"),
        max_rows=10,
    )
    for u in users:
        print(u)
        sid = u.get("User Security ID")
        if not sid:
            continue
        ac = client.query(
            """
            SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES
            WHERE TABLE_NAME LIKE '%Access Control%437dbf0e%'
              AND TABLE_NAME NOT LIKE '%VSIFT%'
            """,
            max_rows=5,
        )
        if not ac:
            continue
        act = ac[0]["TABLE_NAME"]
        ps = client.query(
            f"""
            SELECT TOP 30 [Role ID], [Company Name]
            FROM [dbo].[{act}]
            WHERE [User Security ID] = ?
            """,
            (sid,),
            max_rows=30,
        )
        print("  Permission sets / roles:", ps)


if __name__ == "__main__":
    main()
    count_unclassified()
    find_rafael_permissions()