SET NOCOUNT ON;

DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColCreadaFact sysname = N'Creada su facturaci' + NCHAR(0x00F3) + N'n$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColFactIniciada sysname = N'Facturacion Iniciada$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColCreadaPrepago sysname = N'Creada facturaci' + NCHAR(0x00F3) + N'n Prepago$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @sql nvarchar(max) = N'
WITH Borradores AS (
    SELECT RTRIM(be.[' + @ColContrato + N']) AS Contrato,
           SUM(CASE WHEN b.[Document Type] = 2 THEN 1 ELSE 0 END) AS BorradoresFactura,
           SUM(CASE WHEN b.[Document Type] = 3 THEN 1 ELSE 0 END) AS BorradoresAbono
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
      ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
    WHERE b.[Document Type] IN (2, 3)
      AND ISNULL(RTRIM(be.[' + @ColContrato + N']), N'''') <> N''''
    GROUP BY RTRIM(be.[' + @ColContrato + N'])
),
FacturasReg AS (
    SELECT RTRIM(sie.[' + @ColContrato + N']) AS Contrato, COUNT(*) AS FacturasRegistradas
    FROM dbo.[Grepsa$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972] si
    INNER JOIN dbo.[Grepsa$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] sie
      ON sie.[No_] = si.[No_]
    WHERE ISNULL(RTRIM(sie.[' + @ColContrato + N']), N'''') <> N''''
    GROUP BY RTRIM(sie.[' + @ColContrato + N'])
),
Propuestas AS (
    SELECT RTRIM(fp.[No_ Contrato]) AS Contrato, COUNT(*) AS LineasFacturasPropuestas
    FROM dbo.[Grepsa$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
    GROUP BY RTRIM(fp.[No_ Contrato])
)
SELECT N''Grepsa'' AS Empresa,
       c.[No_] AS Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       CONVERT(date, c.[Posting Date]) AS FechaRegistro,
       ISNULL(e.[' + @ColCreadaFact + N'], 0) AS CreadaSuFacturacion,
       ISNULL(e.[' + @ColFactIniciada + N'], 0) AS FacturacionIniciada,
       ISNULL(e.[' + @ColCreadaPrepago + N'], 0) AS CreadaFacturacionPrepago,
       ISNULL(br.BorradoresFactura, 0) AS BorradoresFactura,
       ISNULL(br.BorradoresAbono, 0) AS BorradoresAbono,
       ISNULL(fr.FacturasRegistradas, 0) AS FacturasRegistradas,
       ISNULL(pr.LineasFacturasPropuestas, 0) AS LineasFacturasPropuestas
FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = c.[Document Type] AND e.[No_] = c.[No_]
LEFT JOIN Borradores br ON br.Contrato = c.[No_]
LEFT JOIN FacturasReg fr ON fr.Contrato = c.[No_]
LEFT JOIN Propuestas pr ON pr.Contrato = c.[No_]
WHERE c.[Document Type] = 1
  AND ISNULL(e.[' + @ColCreadaFact + N'], 0) = 1
  AND ISNULL(br.BorradoresFactura, 0) = 0
  AND ISNULL(br.BorradoresAbono, 0) = 0
ORDER BY c.[No_];';
EXEC sp_executesql @sql;

SET @sql = N'
WITH Borradores AS (
    SELECT RTRIM(be.[' + @ColContrato + N']) AS Contrato,
           SUM(CASE WHEN b.[Document Type] = 2 THEN 1 ELSE 0 END) AS BorradoresFactura,
           SUM(CASE WHEN b.[Document Type] = 3 THEN 1 ELSE 0 END) AS BorradoresAbono
    FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
      ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
    WHERE b.[Document Type] IN (2, 3)
      AND ISNULL(RTRIM(be.[' + @ColContrato + N']), N'''') <> N''''
    GROUP BY RTRIM(be.[' + @ColContrato + N'])
),
FacturasReg AS (
    SELECT RTRIM(sie.[' + @ColContrato + N']) AS Contrato, COUNT(*) AS FacturasRegistradas
    FROM dbo.[Malla Publicidad$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972] si
    INNER JOIN dbo.[Malla Publicidad$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] sie
      ON sie.[No_] = si.[No_]
    WHERE ISNULL(RTRIM(sie.[' + @ColContrato + N']), N'''') <> N''''
    GROUP BY RTRIM(sie.[' + @ColContrato + N'])
),
Propuestas AS (
    SELECT RTRIM(fp.[No_ Contrato]) AS Contrato, COUNT(*) AS LineasFacturasPropuestas
    FROM dbo.[Malla Publicidad$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
    GROUP BY RTRIM(fp.[No_ Contrato])
)
SELECT N''Malla Publicidad'' AS Empresa,
       c.[No_] AS Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       CONVERT(date, c.[Posting Date]) AS FechaRegistro,
       ISNULL(e.[' + @ColCreadaFact + N'], 0) AS CreadaSuFacturacion,
       ISNULL(e.[' + @ColFactIniciada + N'], 0) AS FacturacionIniciada,
       ISNULL(e.[' + @ColCreadaPrepago + N'], 0) AS CreadaFacturacionPrepago,
       ISNULL(br.BorradoresFactura, 0) AS BorradoresFactura,
       ISNULL(br.BorradoresAbono, 0) AS BorradoresAbono,
       ISNULL(fr.FacturasRegistradas, 0) AS FacturasRegistradas,
       ISNULL(pr.LineasFacturasPropuestas, 0) AS LineasFacturasPropuestas
FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = c.[Document Type] AND e.[No_] = c.[No_]
LEFT JOIN Borradores br ON br.Contrato = c.[No_]
LEFT JOIN FacturasReg fr ON fr.Contrato = c.[No_]
LEFT JOIN Propuestas pr ON pr.Contrato = c.[No_]
WHERE c.[Document Type] = 1
  AND ISNULL(e.[' + @ColCreadaFact + N'], 0) = 1
  AND ISNULL(br.BorradoresFactura, 0) = 0
  AND ISNULL(br.BorradoresAbono, 0) = 0
ORDER BY c.[No_];';
EXEC sp_executesql @sql;
