SET NOCOUNT ON;

DECLARE @proy nvarchar(20) = 'PR26-M1736';
DECLARE @cProjHdr nvarchar(256);
DECLARE @hdrExt int = (SELECT object_id FROM sys.tables WHERE name = 'Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext');
SELECT @cProjHdr = name FROM sys.columns WHERE object_id = @hdrExt AND name LIKE 'N%Proyecto$7a7d3479-e693-4f3d-8336-aac424523182';

-- Antes
DECLARE @sql nvarchar(max);
SET @sql = N'SELECT e.['+@cProjHdr+N'] AS N_Proyecto_Cab FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e WHERE e.[Document Type]=3 AND e.[No_]=''FBO26-04237''';
EXEC sp_executesql @sql;

SELECT l.[Line No_], l.[Job No_], le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] AS ProyOrig
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
LEFT JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
  ON l.[Document Type]=le.[Document Type] AND l.[Document No_]=le.[Document No_] AND l.[Line No_]=le.[Line No_]
WHERE l.[Document Type]=3 AND l.[Document No_]='FBO26-04237';

-- Cabecera: Nº Proyecto
SET @sql = N'
UPDATE e SET e.['+@cProjHdr+N'] = @p
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
WHERE e.[Document Type]=3 AND e.[No_]=''FBO26-04237'' AND ISNULL(e.['+@cProjHdr+N'],'''')=''''';
EXEC sp_executesql @sql, N'@p code(20)', @p=@proy;

-- Línea: Job No_
UPDATE l
SET l.[Job No_] = @proy
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
WHERE l.[Document Type]=3 AND l.[Document No_]='FBO26-04237'
  AND ISNULL(l.[Job No_], '') = '';

SELECT @@ROWCOUNT AS LineRowsUpdated;

-- Después
SET @sql = N'SELECT e.['+@cProjHdr+N'] AS N_Proyecto_Cab FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e WHERE e.[Document Type]=3 AND e.[No_]=''FBO26-04237''';
EXEC sp_executesql @sql;

SELECT l.[Line No_], l.[Job No_], le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] AS ProyOrig
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
LEFT JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
  ON l.[Document Type]=le.[Document Type] AND l.[Document No_]=le.[Document No_] AND l.[Line No_]=le.[Line No_]
WHERE l.[Document Type]=3 AND l.[Document No_]='FBO26-04237';
