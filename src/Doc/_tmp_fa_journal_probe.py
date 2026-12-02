import os, sys
from pathlib import Path
AGENTEBC = Path(r"C:\Users\Andres\Source\Python\AgenteBc")
sys.path.insert(0, str(AGENTEBC / "src"))
from dotenv import load_dotenv
load_dotenv(AGENTEBC / ".env")
os.environ.setdefault("AGENTEBC_SQL_ENV_FILE", str(AGENTEBC / "db.local.env"))
from agentebc.config import Settings, _legacy_sql_connection_string
from agentebc.sql_reader import SqlReadOnlyClient
Settings.load_fresh()
os.environ["SQL_SERVER"] = "192.168.10.190"
c = SqlReadOnlyClient(_legacy_sql_connection_string())

fajl = "[dbo].[Malla Publicidad$FA Journal Line$437dbf0e-84ff-417a-965d-ed2bb9650972]"
gjl = "[dbo].[Malla Publicidad$Gen_ Journal Line$437dbf0e-84ff-417a-965d-ed2bb9650972]"

rows = c.query(f"SELECT COUNT(*) AS n FROM {fajl}", (), max_rows=1)
print("FA Journal lines total", rows[0]["n"])

rows2 = c.query(
    f"""SELECT [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
        COUNT(*) AS c, MIN([Posting Date]) AS dmin, MAX([Posting Date]) AS dmax,
        SUM(CASE WHEN [FA Posting Type]=1 THEN 1 ELSE 0 END) AS dep_lines
    FROM {fajl}
    GROUP BY [Journal Template Name], [Journal Batch Name]
    ORDER BY MAX([Posting Date]) DESC""",
    (),
    max_rows=30,
)
print("FA batches:")
for r in rows2:
    print(dict(r))

g68 = c.query(
    f"""SELECT TOP 50 [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
        [Line No_], [Posting Date], [Account No_], [Amount], [Dimension Set ID],
        [Document No_], [Description], [FA Posting Type]
    FROM {gjl}
    WHERE [Account No_] LIKE N'68%'
    ORDER BY [Posting Date] DESC, [Journal Batch Name], [Line No_]""",
    (),
    max_rows=50,
)
print(f"\nGen Journal 68* lines (top 50 by date): {len(g68)}")
for r in g68:
    print(dict(r))

g68_nov = c.query(
    f"""SELECT [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
        COUNT(*) AS n
    FROM {gjl}
    WHERE [Account No_] LIKE N'68%'
      AND [Posting Date] >= '2026-11-01' AND [Posting Date] < '2026-12-01'
    GROUP BY [Journal Template Name], [Journal Batch Name]""",
    (),
    max_rows=20,
)
print("\nBatches 68* nov 2026:", g68_nov)

g68_nov25 = c.query(
    f"""SELECT COUNT(*) AS n FROM {gjl}
    WHERE [Account No_] LIKE N'68%'
      AND [Posting Date] >= '2025-11-01' AND [Posting Date] < '2025-12-01'""",
    (),
    max_rows=1,
)
print("Gen 68 nov 2025:", g68_nov25)

# líneas con FA Posting Type amortización en diario general
fa_post = c.query(
    f"""SELECT TOP 40 [Journal Template Name] AS tmpl, [Journal Batch Name] AS batch,
        [Line No_], [Posting Date], [Account No_], [Amount], [Dimension Set ID],
        [FA Posting Type], [Depreciation Book Code]
    FROM {gjl}
    WHERE [FA Posting Type] = 1
    ORDER BY [Posting Date] DESC""",
    (),
    max_rows=40,
)
print(f"\nGen Journal FA Posting Type=1: {len(fa_post)}")
for r in fa_post[:20]:
    print(dict(r))

cols = c.query(
    """SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = N'Malla Publicidad$FA Journal Line$437dbf0e-84ff-417a-965d-ed2bb9650972'
    AND (COLUMN_NAME LIKE '%Dimension%' OR COLUMN_NAME LIKE '%dim%')
    ORDER BY ORDINAL_POSITION""",
    (),
    max_rows=50,
)
print("\nFA Journal dim columns:")
for r in cols:
    print(r["COLUMN_NAME"])