SET NOCOUNT ON;

DECLARE @EmptyDate date = '1753-01-01';
DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColFechaVenc sysname = N'Fecha Vencimiento$7a7d3479-e693-4f3d-8336-aac424523182';

-- Contratos con borradores sin Fecha Vencimiento que NO tienen filas en Facturas Propuestas
DECLARE @sql nvarchar(max) = N'
WITH Afectados AS (
    SELECT DISTINCT RTRIM(e.[' + @ColContrato + N']) AS Contrato
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
      ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]
    WHERE b.[Document Type] = 2
      AND (e.[' + @ColFechaVenc + N'] IS NULL
           OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)
      AND ISNULL(RTRIM(e.[' + @ColContrato + N']), N'''') <> N''''
)
SELECT N''Grepsa'' AS Empresa,
       a.Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       (SELECT COUNT(*)
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b2
        INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e2
          ON e2.[Document Type] = b2.[Document Type] AND e2.[No_] = b2.[No_]
        WHERE b2.[Document Type] = 2
          AND RTRIM(e2.[' + @ColContrato + N']) = a.Contrato
          AND (e2.[' + @ColFechaVenc + N'] IS NULL
               OR CONVERT(date, e2.[' + @ColFechaVenc + N']) <= @EmptyDate)) AS BorradoresSinFV,
       (SELECT MIN(CONVERT(date, b2.[Posting Date]))
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b2
        INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e2
          ON e2.[Document Type] = b2.[Document Type] AND e2.[No_] = b2.[No_]
        WHERE b2.[Document Type] = 2
          AND RTRIM(e2.[' + @ColContrato + N']) = a.Contrato
          AND (e2.[' + @ColFechaVenc + N'] IS NULL
               OR CONVERT(date, e2.[' + @ColFechaVenc + N']) <= @EmptyDate)) AS MinFechaRegistro,
       (SELECT MAX(CONVERT(date, b2.[Posting Date]))
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b2
        INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e2
          ON e2.[Document Type] = b2.[Document Type] AND e2.[No_] = b2.[No_]
        WHERE b2.[Document Type] = 2
          AND RTRIM(e2.[' + @ColContrato + N']) = a.Contrato
          AND (e2.[' + @ColFechaVenc + N'] IS NULL
               OR CONVERT(date, e2.[' + @ColFechaVenc + N']) <= @EmptyDate)) AS MaxFechaRegistro
FROM Afectados a
LEFT JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
  ON c.[Document Type] = 1 AND c.[No_] = a.Contrato
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.[Grepsa$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
    WHERE RTRIM(fp.[No_ Contrato]) = a.Contrato)
ORDER BY a.Contrato;';
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;

SET @sql = N'
WITH Afectados AS (
    SELECT DISTINCT RTRIM(e.[' + @ColContrato + N']) AS Contrato
    FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
    INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
      ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]
    WHERE b.[Document Type] = 2
      AND (e.[' + @ColFechaVenc + N'] IS NULL
           OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)
      AND ISNULL(RTRIM(e.[' + @ColContrato + N']), N'''') <> N''''
)
SELECT N''Malla Publicidad'' AS Empresa,
       a.Contrato,
       c.[Sell-to Customer Name] AS Cliente,
       (SELECT COUNT(*)
        FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b2
        INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e2
          ON e2.[Document Type] = b2.[Document Type] AND e2.[No_] = b2.[No_]
        WHERE b2.[Document Type] = 2
          AND RTRIM(e2.[' + @ColContrato + N']) = a.Contrato
          AND (e2.[' + @ColFechaVenc + N'] IS NULL
               OR CONVERT(date, e2.[' + @ColFechaVenc + N']) <= @EmptyDate)) AS BorradoresSinFV,
       (SELECT MIN(CONVERT(date, b2.[Posting Date]))
        FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b2
        INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e2
          ON e2.[Document Type] = b2.[Document Type] AND e2.[No_] = b2.[No_]
        WHERE b2.[Document Type] = 2
          AND RTRIM(e2.[' + @ColContrato + N']) = a.Contrato
          AND (e2.[' + @ColFechaVenc + N'] IS NULL
               OR CONVERT(date, e2.[' + @ColFechaVenc + N']) <= @EmptyDate)) AS MinFechaRegistro,
       (SELECT MAX(CONVERT(date, b2.[Posting Date]))
        FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b2
        INNER JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e2
          ON e2.[Document Type] = b2.[Document Type] AND e2.[No_] = b2.[No_]
        WHERE b2.[Document Type] = 2
          AND RTRIM(e2.[' + @ColContrato + N']) = a.Contrato
          AND (e2.[' + @ColFechaVenc + N'] IS NULL
               OR CONVERT(date, e2.[' + @ColFechaVenc + N']) <= @EmptyDate)) AS MaxFechaRegistro
FROM Afectados a
LEFT JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] c
  ON c.[Document Type] = 1 AND c.[No_] = a.Contrato
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.[Malla Publicidad$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182] fp
    WHERE RTRIM(fp.[No_ Contrato]) = a.Contrato)
ORDER BY a.Contrato;';
EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;
