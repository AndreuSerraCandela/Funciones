SET NOCOUNT ON;

SELECT [No_], [Sell-to Customer No_], [Posting Date], [Order No_]
FROM [Menorca de Publicidad, S_A_$Sales Shipment Header$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [No_] IN ('ALV26-H0108','ALV26-H0109');

SELECT [Document No_], COUNT(*) AS Lineas
FROM [Menorca de Publicidad, S_A_$Sales Shipment Line$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Document No_] IN ('ALV26-H0108','ALV26-H0109')
GROUP BY [Document No_];

-- ME261061 ext contrato
DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @sql nvarchar(max) = N'
SELECT b.[No_], h.[Shipping No_], RTRIM(e.[' + @ColContrato + N']) AS Contrato
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
INNER JOIN [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b ON 1=1
INNER JOIN [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
WHERE h.[Document Type]=2 AND h.[No_] IN (N''ME261034'',N''ME261037'',N''ME261061'')';
EXEC sp_executesql @sql;