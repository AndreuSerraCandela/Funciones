SET NOCOUNT ON;

DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColProy sysname = N'N' + NCHAR(0x00BA) + N' Proyecto$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColCreadaFact sysname = N'Creada su facturaci' + NCHAR(0x00F3) + N'n$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @sql nvarchar(max) = N'
WITH Contratos AS (
    SELECT c.[No_] AS Contrato,
           RTRIM(e.[' + @ColProy + N']) AS Proyecto
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
      ON e.[Document Type] = c.[Document Type] AND e.[No_] = c.[No_]
    WHERE c.[Document Type] = 1
      AND ISNULL(e.[' + @ColCreadaFact + N'], 0) = 1
),
Borradores AS (
    SELECT RTRIM(be.[' + @ColContrato + N']) AS Contrato,
           RTRIM(be.[' + @ColProy + N']) AS Proyecto,
           SUM(CASE WHEN b.[Document Type] = 2 THEN 1 ELSE 0 END) AS BorrFactura,
           SUM(CASE WHEN b.[Document Type] = 3 THEN 1 ELSE 0 END) AS BorrAbono
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
      ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
    WHERE b.[Document Type] IN (2, 3)
    GROUP BY RTRIM(be.[' + @ColContrato + N']), RTRIM(be.[' + @ColProy + N'])
),
Propuestas AS (
    SELECT RTRIM(fp.[No_ Contrato]) AS Contrato, COUNT(*) AS LineasPropuesta
    FROM dbo.[Grepsa$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
    GROUP BY RTRIM(fp.[No_ Contrato])
),
Base AS (
    SELECT ct.Contrato,
           ISNULL(br.BorrFactura, 0) AS BorrFactura,
           ISNULL(br.BorrAbono, 0) AS BorrAbono,
           ISNULL(pr.LineasPropuesta, 0) AS LineasPropuesta
    FROM Contratos ct
    LEFT JOIN Borradores br ON br.Contrato = ct.Contrato AND br.Proyecto = ct.Proyecto
    LEFT JOIN Propuestas pr ON pr.Contrato = ct.Contrato
)
SELECT N''Grepsa'' AS Empresa,
       COUNT(*) AS CreadaSuFacturacion_TRUE,
       SUM(CASE WHEN BorrFactura = 0 AND BorrAbono = 0 THEN 1 ELSE 0 END) AS SinBorradores,
       SUM(CASE WHEN LineasPropuesta = 0 THEN 1 ELSE 0 END) AS SinFacturasPropuestas,
       SUM(CASE WHEN BorrFactura = 0 AND BorrAbono = 0 AND LineasPropuesta = 0 THEN 1 ELSE 0 END) AS SinBorradoresYSinPropuestas,
       SUM(CASE WHEN BorrFactura = 0 AND BorrAbono = 0 AND LineasPropuesta > 0 THEN 1 ELSE 0 END) AS SinBorradoresConPropuestas
FROM Base;';
EXEC sp_executesql @sql;

SET @sql = REPLACE(REPLACE(REPLACE(@sql,
    N'Grepsa$Sales Header', N'Malla Publicidad$Sales Header'),
    N'Grepsa$Facturas Propuestas', N'Malla Publicidad$Facturas Propuestas'),
    N'''Grepsa''', N'''Malla Publicidad''');
EXEC sp_executesql @sql;
