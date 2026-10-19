SET NOCOUNT ON;

DECLARE @cProjHdr nvarchar(256), @sql nvarchar(max);
SELECT @cProjHdr = name FROM sys.columns
WHERE object_id = (SELECT object_id FROM sys.tables WHERE name = 'Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext')
  AND name LIKE 'N%Proyecto$7a7d3479-e693-4f3d-8336-aac424523182';

SELECT le.[No linea proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS NoLinProyIbiza,
       le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] AS ProyOrigIbiza
FROM [Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
WHERE le.[Document No_] = 'AV26-I0051' AND le.[Line No_] = 10000;

SET @sql = N'
UPDATE e SET e.[' + @cProjHdr + N'] = N''PR26-M1736''
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
WHERE e.[Document Type] = 3 AND e.[No_] = N''FBO26-04237''';
EXEC sp_executesql @sql;

UPDATE l SET l.[Job No_] = 'PR26-M1736'
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
WHERE l.[Document Type] = 3 AND l.[Document No_] = 'FBO26-04237';

UPDATE le SET le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] = 'PR26-I0496'
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
WHERE le.[Document Type] = 3 AND le.[Document No_] = 'FBO26-04237';

UPDATE le
SET le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] = ib.NoLin
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
CROSS JOIN (
    SELECT [No linea proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS NoLin
    FROM [Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
    WHERE [Document No_] = 'AV26-I0051' AND [Line No_] = 10000
) ib
WHERE le.[Document Type] = 3 AND le.[Document No_] = 'FBO26-04237' AND le.[Line No_] = 10000
  AND ISNULL(ib.NoLin, 0) <> 0;

SET @sql = N'
SELECT e.[' + @cProjHdr + N'] AS N_Proyecto_Malla, h.[Vendor Cr_ Memo No_]
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON h.[Document Type]=e.[Document Type] AND h.[No_]=e.[No_]
WHERE h.[No_]=''FBO26-04237''';
EXEC sp_executesql @sql;

SELECT l.[Job No_] AS Proyecto_Malla,
       le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] AS Proyecto_Ibiza,
       le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS LinProy
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
  ON l.[Document Type]=le.[Document Type] AND l.[Document No_]=le.[Document No_] AND l.[Line No_]=le.[Line No_]
WHERE l.[Document Type]=3 AND l.[Document No_]='FBO26-04237';
