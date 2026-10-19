SET NOCOUNT ON;

DECLARE @hdrOid int, @linOid int, @hdrExtOid int, @linExtOid int;
DECLARE @cProjHdr nvarchar(256), @cProjLin nvarchar(256), @cJobLin nvarchar(256), @cLinProy nvarchar(256);
DECLARE @sql nvarchar(max);

SELECT @hdrOid = object_id FROM sys.tables WHERE name = 'Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972';
SELECT @linOid = object_id FROM sys.tables WHERE name = 'Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972';
SELECT @hdrExtOid = object_id FROM sys.tables WHERE name = 'Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext';
SELECT @linExtOid = object_id FROM sys.tables WHERE name = 'Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext';

SELECT @cProjHdr = name FROM sys.columns WHERE object_id = @hdrExtOid AND name LIKE 'N%Proyecto$7a7d3479-e693-4f3d-8336-aac424523182';
SELECT @cJobLin = name FROM sys.columns WHERE object_id = @linOid AND name = 'Job No_';
SELECT @cLinProy = name FROM sys.columns WHERE object_id = @linExtOid AND name LIKE 'Linea de proyecto$7a7d3479%';
SELECT @cProjLin = name FROM sys.columns WHERE object_id = @linExtOid AND name LIKE 'N%Proyecto$7a7d3479%';

SELECT @hdrOid AS HdrOid, @linOid AS LinOid, @cProjHdr AS ColProjHdr, @cJobLin AS ColJobLin, @cLinProy AS ColLinProy;

SET @sql = N'
SELECT h.[No_], h.[Document Type], h.[Buy-from Vendor No_], h.[Vendor Cr_ Memo No_], h.[Applies-to Doc_ No_],
       e.[' + @cProjHdr + N'] AS N_Proyecto_Cab
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
LEFT JOIN [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
  ON h.[No_] = e.[No_] AND h.[Document Type] = e.[Document Type]
WHERE h.[No_] = ''FBO26-04237''';
EXEC sp_executesql @sql;

SET @sql = N'
SELECT l.[Line No_], l.[Type], l.[No_], l.[Description], l.[Job No_], l.[Amount Including VAT],
       le.[' + ISNULL(@cLinProy, N'Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182') + N'] AS Linea_Proyecto
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
LEFT JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le
  ON l.[Document Type] = le.[Document Type] AND l.[Document No_] = le.[Document No_] AND l.[Line No_] = le.[Line No_]
WHERE l.[Document Type] = 3 AND l.[Document No_] = ''FBO26-04237''
ORDER BY l.[Line No_]';
EXEC sp_executesql @sql;

-- Factura compra origen si aplica
SELECT [No_], [Document Type], [Buy-from Vendor No_], [Vendor Invoice No_], [Posting Date]
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [No_] IN (
    SELECT [Applies-to Doc_ No_] FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972]
    WHERE [No_] = 'FBO26-04237' AND [Document Type] = 3
);

SELECT h.[No_], h.[Posting Date]
FROM [Malla Publicidad$Purch_ Inv_ Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[Vendor Invoice No_] LIKE '%04237%' OR h.[No_] LIKE '%04237%';
