SET NOCOUNT ON;



DECLARE @EmptyDate date = '1753-01-01';

DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @ColFechaVenc sysname = N'Fecha Vencimiento$7a7d3479-e693-4f3d-8336-aac424523182';



-- Resumen Grepsa (Document Type 2 = borrador factura venta)

DECLARE @sql nvarchar(max) = N'

SELECT N''Grepsa'' AS Empresa,

       COUNT(*) AS BorradoresFactura,

       SUM(CASE WHEN e.[No_] IS NULL THEN 1 ELSE 0 END) AS SinFilaExt,

       SUM(CASE WHEN e.[No_] IS NOT NULL

                 AND (e.[' + @ColFechaVenc + N'] IS NULL

                      OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)

            THEN 1 ELSE 0 END) AS SinFechaVencimiento,

       SUM(CASE WHEN e.[No_] IS NOT NULL

                 AND e.[' + @ColFechaVenc + N'] IS NOT NULL

                 AND CONVERT(date, e.[' + @ColFechaVenc + N']) > @EmptyDate

            THEN 1 ELSE 0 END) AS ConFechaVencimiento,

       SUM(CASE WHEN e.[No_] IS NOT NULL

                 AND (e.[' + @ColFechaVenc + N'] IS NULL

                      OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)

                 AND ISNULL(e.[' + @ColContrato + N'], N'''') <> N''''

            THEN 1 ELSE 0 END) AS SinFV_ConContrato

FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b

LEFT JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e

  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]

WHERE b.[Document Type] = 2;';

EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;



SET @sql = N'

SELECT N''Malla Publicidad'' AS Empresa,

       COUNT(*) AS BorradoresFactura,

       SUM(CASE WHEN e.[No_] IS NULL THEN 1 ELSE 0 END) AS SinFilaExt,

       SUM(CASE WHEN e.[No_] IS NOT NULL

                 AND (e.[' + @ColFechaVenc + N'] IS NULL

                      OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)

            THEN 1 ELSE 0 END) AS SinFechaVencimiento,

       SUM(CASE WHEN e.[No_] IS NOT NULL

                 AND e.[' + @ColFechaVenc + N'] IS NOT NULL

                 AND CONVERT(date, e.[' + @ColFechaVenc + N']) > @EmptyDate

            THEN 1 ELSE 0 END) AS ConFechaVencimiento,

       SUM(CASE WHEN e.[No_] IS NOT NULL

                 AND (e.[' + @ColFechaVenc + N'] IS NULL

                      OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= @EmptyDate)

                 AND ISNULL(e.[' + @ColContrato + N'], N'''') <> N''''

            THEN 1 ELSE 0 END) AS SinFV_ConContrato

FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b

LEFT JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e

  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]

WHERE b.[Document Type] = 2;';

EXEC sp_executesql @sql, N'@EmptyDate date', @EmptyDate = @EmptyDate;



SET @sql = N'

SELECT TOP 10 N''Grepsa'' AS Empresa, b.[No_], b.[Sell-to Customer Name],

       b.[Posting Date], b.[Due Date],

       e.[' + @ColFechaVenc + N'] AS FechaVencimiento,

       e.[' + @ColContrato + N'] AS Contrato

FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b

LEFT JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e

  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]

WHERE b.[Document Type] = 2

  AND (e.[' + @ColFechaVenc + N'] IS NULL

       OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= ''1753-01-01'')

ORDER BY b.[Posting Date] DESC;';

EXEC sp_executesql @sql;



SET @sql = N'

SELECT TOP 10 N''Malla Publicidad'' AS Empresa, b.[No_], b.[Sell-to Customer Name],

       b.[Posting Date], b.[Due Date],

       e.[' + @ColFechaVenc + N'] AS FechaVencimiento,

       e.[' + @ColContrato + N'] AS Contrato

FROM dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b

LEFT JOIN dbo.[Malla Publicidad$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e

  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]

WHERE b.[Document Type] = 2

  AND (e.[' + @ColFechaVenc + N'] IS NULL

       OR CONVERT(date, e.[' + @ColFechaVenc + N']) <= ''1753-01-01'')

ORDER BY b.[Posting Date] DESC;';

EXEC sp_executesql @sql;


