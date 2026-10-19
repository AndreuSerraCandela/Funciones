SET NOCOUNT ON;

DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColCreadaFact sysname = N'Creada su facturaci' + NCHAR(0x00F3) + N'n$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColFactIniciada sysname = N'Facturacion Iniciada$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColCreadaPrepago sysname = N'Creada facturaci' + NCHAR(0x00F3) + N'n Prepago$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @sql nvarchar(max) = N'
SELECT N''Grepsa'' AS Empresa,
       c.[No_] AS Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       c.[Posting Date] AS FechaRegistro,
       ISNULL(e.[' + @ColCreadaFact + N'], 0) AS CreadaSuFacturacion,
       ISNULL(e.[' + @ColFactIniciada + N'], 0) AS FacturacionIniciada,
       ISNULL(e.[' + @ColCreadaPrepago + N'], 0) AS CreadaFacturacionPrepago,
       (SELECT COUNT(*)
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
        INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
          ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
        WHERE b.[Document Type] = 2
          AND RTRIM(be.[' + @ColContrato + N']) = c.[No_]) AS BorradoresFactura,
       (SELECT COUNT(*)
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
        INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
          ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
        WHERE b.[Document Type] = 3
          AND RTRIM(be.[' + @ColContrato + N']) = c.[No_]) AS BorradoresAbono,
       (SELECT COUNT(*)
        FROM dbo.[Grepsa$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972] si
        INNER JOIN dbo.[Grepsa$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] sie
          ON sie.[No_] = si.[No_]
        WHERE RTRIM(sie.[' + @ColContrato + N']) = c.[No_]) AS FacturasRegistradas,
       (SELECT COUNT(*)
        FROM dbo.[Grepsa$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
        WHERE RTRIM(fp.[No_ Contrato]) = c.[No_]) AS LineasFacturasPropuestas
FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = c.[Document Type] AND e.[No_] = c.[No_]
WHERE c.[Document Type] = 1
  AND ISNULL(e.[' + @ColCreadaFact + N'], 0) = 1
  AND NOT EXISTS (
      SELECT 1
      FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
      INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
        ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
      WHERE b.[Document Type] IN (2, 3)
        AND RTRIM(be.[' + @ColContrato + N']) = c.[No_])
ORDER BY c.[No_];';
EXEC sp_executesql @sql;

SET @sql = N'
SELECT N''Malla Publicidad'' AS Empresa,
       c.[No_] AS Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       c.[Posting Date] AS FechaRegistro,
       ISNULL(e.[' + @ColCreadaFact + N'], 0) AS CreadaSuFacturacion,
       ISNULL(e.[' + @ColFactIniciada + N'], 0) AS FacturacionIniciada,
       ISNULL(e.[' + @ColCreadaPrepago + N'], 0) AS CreadaFacturacionPrepago,
       (SELECT COUNT(*)
        FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
        INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
          ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
        WHERE b.[Document Type] = 2
          AND RTRIM(be.[' + @ColContrato + N']) = c.[No_]) AS BorradoresFactura,
       (SELECT COUNT(*)
        FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
        INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
          ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
        WHERE b.[Document Type] = 3
          AND RTRIM(be.[' + @ColContrato + N']) = c.[No_]) AS BorradoresAbono,
       (SELECT COUNT(*)
        FROM dbo.[Malla Publicidad$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972] si
        INNER JOIN dbo.[Malla Publicidad$Sales Invoice Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] sie
          ON sie.[No_] = si.[No_]
        WHERE RTRIM(sie.[' + @ColContrato + N']) = c.[No_]) AS FacturasRegistradas,
       (SELECT COUNT(*)
        FROM dbo.[Malla Publicidad$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
        WHERE RTRIM(fp.[No_ Contrato]) = c.[No_]) AS LineasFacturasPropuestas
FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = c.[Document Type] AND e.[No_] = c.[No_]
WHERE c.[Document Type] = 1
  AND ISNULL(e.[' + @ColCreadaFact + N'], 0) = 1
  AND NOT EXISTS (
      SELECT 1
      FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
      INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
        ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
      WHERE b.[Document Type] IN (2, 3)
        AND RTRIM(be.[' + @ColContrato + N']) = c.[No_])
ORDER BY c.[No_];';
EXEC sp_executesql @sql;
