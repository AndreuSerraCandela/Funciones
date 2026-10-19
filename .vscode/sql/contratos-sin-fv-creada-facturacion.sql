SET NOCOUNT ON;

DECLARE @EmptyDate date = '1753-01-01';
DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColFechaVenc sysname = N'Fecha Vencimiento$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColCreada sysname = N'Creada su facturaci' + NCHAR(0x00F3) + N'n$7a7d3479-e693-4f3d-8336-aac424523182';

-- Resumen: contratos distintos con al menos un borrador factura sin Fecha Vencimiento
DECLARE @sql nvarchar(max) = N'
WITH Afectados AS (
    SELECT DISTINCT RTRIM(be.[' + @ColContrato + N']) AS Contrato
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
      ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
    WHERE b.[Document Type] = 2
      AND (be.[' + @ColFechaVenc + N'] IS NULL
           OR CONVERT(date, be.[' + @ColFechaVenc + N']) <= @EmptyDate)
      AND ISNULL(RTRIM(be.[' + @ColContrato + N']), N'''') <> N''''
)
SELECT N''Grepsa'' AS Empresa,
       COUNT(*) AS ContratosConBorradorSinFV,
       SUM(CASE WHEN ISNULL(ce.[' + @ColCreada + N'], 0) = 1 THEN 1 ELSE 0 END) AS CreadaSuFacturacion_1,
       SUM(CASE WHEN c.[No_] IS NULL THEN 1 ELSE 0 END) AS ContratoNoEncontrado,
       SUM(CASE WHEN c.[No_] IS NOT NULL AND ISNULL(ce.[' + @ColCreada + N'], 0) = 0 THEN 1 ELSE 0 END) AS CreadaSuFacturacion_0
FROM Afectados a
LEFT JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
  ON c.[Document Type] = 1 AND c.[No_] = a.Contrato
LEFT JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] ce
  ON ce.[Document Type] = c.[Document Type] AND ce.[No_] = c.[No_];';
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;

SET @sql = REPLACE(REPLACE(@sql,
    N'Grepsa$Sales Header', N'Malla Publicidad$Sales Header'),
    N'''Grepsa''', N'''Malla Publicidad''');
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;

-- Listado solo Creada su facturación = 1
SET @sql = N'
WITH Afectados AS (
    SELECT DISTINCT RTRIM(be.[' + @ColContrato + N']) AS Contrato
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
      ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
    WHERE b.[Document Type] = 2
      AND (be.[' + @ColFechaVenc + N'] IS NULL
           OR CONVERT(date, be.[' + @ColFechaVenc + N']) <= @EmptyDate)
      AND ISNULL(RTRIM(be.[' + @ColContrato + N']), N'''') <> N''''
),
BorradoresSinFV AS (
    SELECT RTRIM(be.[' + @ColContrato + N']) AS Contrato, COUNT(*) AS BorradoresSinFV
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] be
      ON be.[Document Type] = b.[Document Type] AND be.[No_] = b.[No_]
    WHERE b.[Document Type] = 2
      AND (be.[' + @ColFechaVenc + N'] IS NULL
           OR CONVERT(date, be.[' + @ColFechaVenc + N']) <= @EmptyDate)
    GROUP BY RTRIM(be.[' + @ColContrato + N'])
)
SELECT N''Grepsa'' AS Empresa,
       a.Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       bs.BorradoresSinFV,
       (SELECT COUNT(*)
        FROM dbo.[Grepsa$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
        WHERE RTRIM(fp.[No_ Contrato]) = a.Contrato) AS LineasPropuesta
FROM Afectados a
INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
  ON c.[Document Type] = 1 AND c.[No_] = a.Contrato
INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] ce
  ON ce.[Document Type] = c.[Document Type] AND ce.[No_] = c.[No_]
INNER JOIN BorradoresSinFV bs ON bs.Contrato = a.Contrato
WHERE ISNULL(ce.[' + @ColCreada + N'], 0) = 1
ORDER BY a.Contrato;';
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;

SET @sql = REPLACE(REPLACE(REPLACE(@sql,
    N'Grepsa$Sales Header', N'Malla Publicidad$Sales Header'),
    N'Grepsa$Facturas Propuestas', N'Malla Publicidad$Facturas Propuestas'),
    N'''Grepsa''', N'''Malla Publicidad''');
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;
