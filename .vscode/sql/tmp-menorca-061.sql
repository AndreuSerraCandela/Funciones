SET NOCOUNT ON;
DECLARE @ColContrato sysname = N'N' + NCHAR(0x00BA) + N' Contrato$7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @sql nvarchar(max);

SET @sql = N'SELECT RTRIM(e.[' + @ColContrato + N']) AS Contrato FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e WHERE e.[Document Type]=2 AND e.[No_]=N''ME261061''';
EXEC sp_executesql @sql;

SELECT [Line No_], [Type], [No_], [Description], [Quantity], [Unit Price], [Line Amount], [Qty_ to Invoice]
FROM [Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Document Type]=2 AND [Document No_]='ME261061';