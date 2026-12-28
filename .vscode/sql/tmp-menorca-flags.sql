SET NOCOUNT ON;
DECLARE @ColAlbaran sysname = N'Albar' + NCHAR(0x00E1) + N'n$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @sql nvarchar(max) = N'
SELECT h.[No_], h.[Invoice], h.[Ship], h.[Shipping No_],
       ISNULL(e.[' + @ColAlbaran + N'],0) AS Albaran
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
LEFT JOIN [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type]=h.[Document Type] AND e.[No_]=h.[No_]
WHERE h.[No_] IN (N''ME261034'',N''ME261037'',N''ME261061'') AND h.[Document Type]=2';
EXEC sp_executesql @sql;