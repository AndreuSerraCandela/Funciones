SET NOCOUNT ON;

DECLARE @EmptyDate date = '1753-01-01';
DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColFechaVenc sysname = N'Fecha Vencimiento$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @sql nvarchar(max) = N'
SELECT N''Grepsa'' AS Empresa,
       RTRIM(e.[' + @ColContrato + N']) AS Contrato,
       COUNT(*) AS BorradoresSinFV,
       MIN(CONVERT(date, b.[Posting Date])) AS MinFechaRegistro,
       MAX(CONVERT(date, b.[Posting Date])) AS MaxFechaRegistro
FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]
WHERE b.[Document Type] = 2
  AND (e.[' + @ColFechaVenc + N'] IS NULL
       OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)
  AND ISNULL(RTRIM(e.[' + @ColContrato + N']), N'''') <> N''''
GROUP BY RTRIM(e.[' + @ColContrato + N'])
ORDER BY Contrato;';
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;

SET @sql = N'
SELECT N''Malla Publicidad'' AS Empresa,
       RTRIM(e.[' + @ColContrato + N']) AS Contrato,
       COUNT(*) AS BorradoresSinFV,
       MIN(CONVERT(date, b.[Posting Date])) AS MinFechaRegistro,
       MAX(CONVERT(date, b.[Posting Date])) AS MaxFechaRegistro
FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]
WHERE b.[Document Type] = 2
  AND (e.[' + @ColFechaVenc + N'] IS NULL
       OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)
  AND ISNULL(RTRIM(e.[' + @ColContrato + N']), N'''') <> N''''
GROUP BY RTRIM(e.[' + @ColContrato + N'])
ORDER BY Contrato;';
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;
