SET NOCOUNT ON;

DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColTipo sysname = N'Tipo$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColSubtipo sysname = N'Subtipo$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @sql nvarchar(max) = N'
SELECT b.[No_], b.[Document Type],
       e.[' + @ColTipo + N'] AS Tipo,
       e.[' + @ColSubtipo + N'] AS Subtipo,
       RTRIM(e.[' + @ColContrato + N']) AS Contrato
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
INNER JOIN [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON e.[Document Type] = b.[Document Type] AND e.[No_] = b.[No_]
WHERE b.[No_] IN (N''ME261034'',N''ME261037'',N''MHC26-00373'',N''MHC26-00365'')';
EXEC sp_executesql @sql;