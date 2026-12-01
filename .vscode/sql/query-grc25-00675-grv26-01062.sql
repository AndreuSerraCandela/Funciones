SET NOCOUNT ON;

DECLARE @Contrato nvarchar(30) = N'GRC25-00675';
DECLARE @Factura nvarchar(30) = N'GRV26-01062';

DECLARE @ColContrato sysname;
DECLARE @ColCreada sysname;
DECLARE @ColAlbaran sysname;
DECLARE @ColInvoice sysname;

SELECT TOP 1 @ColContrato = c.name
FROM sys.columns c
WHERE c.object_id = OBJECT_ID(N'dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]')
  AND c.name LIKE N'N% Contrato$7a7d3479-e693-4f3d-8336-aac424523182';

SELECT TOP 1 @ColCreada = c.name
FROM sys.columns c
WHERE c.object_id = OBJECT_ID(N'dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]')
  AND c.name LIKE N'Creada su facturaci%$7a7d3479-e693-4f3d-8336-aac424523182';

SELECT TOP 1 @ColAlbaran = c.name
FROM sys.columns c
WHERE c.object_id = OBJECT_ID(N'dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]')
  AND (c.name LIKE N'Albar%$7a7d3479-e693-4f3d-8336-aac424523182' OR c.name LIKE N'Albar%n$7a7d3479%');

SELECT TOP 1 @ColInvoice = c.name
FROM sys.columns c
WHERE c.object_id = OBJECT_ID(N'dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]')
  AND c.name LIKE N'Invoice$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @sql nvarchar(max) = N'
;WITH Docs AS (
    SELECT h.[Document Type], h.[No_]
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
    WHERE h.[No_] IN (@Contrato, @Factura)
    UNION
    SELECT h.[Document Type], h.[No_]
    FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
    INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
      ON e.[Document Type] = h.[Document Type] AND e.[No_] = h.[No_]
    WHERE RTRIM(e.[' + ISNULL(@ColContrato, N'Nº Contrato$7a7d3479-e693-4f3d-8336-aac424523182') + N']) = @Contrato
)
SELECT
    N''SalesHeader'' AS Src,
    h.[Document Type],
    CASE h.[Document Type]
        WHEN 0 THEN N''Quote''
        WHEN 1 THEN N''Order/Contrato''
        WHEN 2 THEN N''Invoice''
        WHEN 3 THEN N''Credit Memo''
        WHEN 4 THEN N''Blanket Order''
        WHEN 5 THEN N''Return Order''
        ELSE CAST(h.[Document Type] AS nvarchar(10))
    END AS DocTypeName,
    RTRIM(h.[No_]) AS No_,
    RTRIM(h.[Sell-to Customer Name]) AS Sell_to_Customer_Name,
    RTRIM(h.[Shipping No_ Series]) AS Shipping_No_Series,
    RTRIM(h.[Shipping No_]) AS Shipping_No_,
    RTRIM(h.[Last Shipping No_]) AS Last_Shipping_No_,
    h.[Invoice] AS Invoice,
    h.[Ship] AS Ship,
    RTRIM(e.[' + ISNULL(@ColContrato, N'Nº Contrato$7a7d3479-e693-4f3d-8336-aac424523182') + N']) AS Ext_Contrato'
    + CASE WHEN @ColCreada IS NOT NULL THEN N', ISNULL(e.[' + @ColCreada + N'], 0) AS Ext_Creada_su_facturacion' ELSE N'' END
    + CASE WHEN @ColAlbaran IS NOT NULL THEN N', ISNULL(e.[' + @ColAlbaran + N'], 0) AS Ext_Albaran' ELSE N'' END
    + CASE WHEN @ColInvoice IS NOT NULL THEN N', ISNULL(e.[' + @ColInvoice + N'], 0) AS Ext_Invoice' ELSE N'' END + N'
FROM Docs d
INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
  ON h.[Document Type] = d.[Document Type] AND h.[No_] = d.[No_]
LEFT JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = h.[Document Type] AND e.[No_] = h.[No_]
ORDER BY h.[Document Type], h.[No_];';

EXEC sp_executesql @sql,
    N'@Contrato nvarchar(30), @Factura nvarchar(30)',
  @Contrato = @Contrato, @Factura = @Factura;

PRINT N'--- Posted Sales Shipment Header (by Order No. or No. in Last/Shipping) ---';

SELECT
    N''PostedShipment'' AS Src,
    RTRIM(sh.[No_]) AS No_,
    RTRIM(sh.[Order No_]) AS Order_No_,
    RTRIM(sh.[Sell-to Customer Name]) AS Sell_to_Customer_Name,
    sh.[Posting Date] AS Posting_Date,
    RTRIM(sh.[External Document No_]) AS External_Document_No_
FROM dbo.[Grepsa$Sales Shipment Header$437dbf0e-84ff-417a-965d-ed2bb9650972] sh
WHERE RTRIM(sh.[Order No_]) = @Contrato
   OR sh.[No_] IN (
        SELECT RTRIM(h.[Last Shipping No_])
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
        WHERE h.[No_] IN (@Contrato, @Factura)
          AND RTRIM(h.[Last Shipping No_]) <> N''''
        UNION
        SELECT RTRIM(h.[Shipping No_])
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
        WHERE h.[No_] IN (@Contrato, @Factura)
          AND RTRIM(h.[Shipping No_]) <> N''''
   )
   OR EXISTS (
        SELECT 1
        FROM dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
        INNER JOIN dbo.[Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
          ON e.[Document Type] = h.[Document Type] AND e.[No_] = h.[No_]
        WHERE RTRIM(e.[Nº Contrato$7a7d3479-e693-4f3d-8336-aac424523182]) = @Contrato
          AND (RTRIM(h.[Last Shipping No_]) = sh.[No_] OR RTRIM(h.[Shipping No_]) = sh.[No_])
   )
ORDER BY sh.[No_];