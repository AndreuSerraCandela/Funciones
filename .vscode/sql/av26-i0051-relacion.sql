SET NOCOUNT ON;

DECLARE @ibLinExt int = (SELECT object_id FROM sys.tables WHERE name = 'Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext');
DECLARE @cLinProy nvarchar(256), @cNoLinProy nvarchar(256), @sql nvarchar(max);
SELECT @cLinProy = name FROM sys.columns WHERE object_id=@ibLinExt AND name LIKE 'Linea de proyecto$7a7d3479%';
SELECT @cNoLinProy = name FROM sys.columns WHERE object_id=@ibLinExt AND name LIKE 'No linea proyecto$7a7d3479%';
IF @cNoLinProy IS NULL
  SELECT @cNoLinProy = name FROM sys.columns WHERE object_id=@ibLinExt AND name LIKE '%linea proyecto$7a7d3479%';

SET @sql = N'
SELECT l.[Line No_], l.[Job No_], le.['+@cLinProy+N'] AS LinProy, le.['+ISNULL(@cNoLinProy,@cLinProy)+N'] AS NoLinProy
FROM [Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
LEFT JOIN [Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
  ON le.[Document No_]=l.[Document No_] AND le.[Line No_]=l.[Line No_]
WHERE l.[Document No_]=''AV26-I0051''';
EXEC sp_executesql @sql;

DECLARE @cMap nvarchar(256);
SELECT @cMap = name FROM sys.columns WHERE object_id=(SELECT object_id FROM sys.tables WHERE name='Malla Publicidad$Job$437dbf0e-84ff-417a-965d-ed2bb9650972') AND name LIKE 'Proyecto en empresa Origen$7a7d3479%';
SET @sql = N'SELECT [No_], ['+@cMap+N'] AS Proy_Ibiza FROM [Malla Publicidad$Job$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_]=''PR26-M1736''';
EXEC sp_executesql @sql;
