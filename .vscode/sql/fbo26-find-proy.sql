SET NOCOUNT ON;

SELECT [No_], [Name] FROM [Malla Publicidad$Vendor$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_] = '71';

SELECT h.[No_], h.[Document Type], h.[Posting Description], l.[Job No_],
       le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] AS ProyOrig,
       le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS LinProy
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
LEFT JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le ON le.[Document Type]=l.[Document Type] AND le.[Document No_]=l.[Document No_] AND le.[Line No_]=l.[Line No_]
WHERE h.[Document Type]=3 AND h.[Buy-from Vendor No_]='71' AND h.[Posting Date] >= '2026-10-01'
  AND h.[No_] <> 'FBO26-04237';

SELECT h.[No_], h.[Posting Date], h.[Posting Description], l.[Job No_], l.[Amount Including VAT]
FROM [Malla Publicidad$Purch_ Inv_ Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Malla Publicidad$Purch_ Inv_ Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document No_]=h.[No_]
WHERE h.[Buy-from Vendor No_]='71' AND h.[Posting Description] LIKE '%01/10/26%'
ORDER BY h.[No_];

-- Buscar PR26-I0496 en cualquier tabla Job (todas empresas Grepsa/Malla)
SELECT 'Malla' AS Co, [No_], [Description] FROM [Malla Publicidad$Job$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_] LIKE '%I0496%';
SELECT 'Grepsa' AS Co, [No_], [Description] FROM [Grepsa$Job$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_] LIKE '%I0496%';

-- IC: factura compra con Vendor Invoice No parecido
SELECT h.[No_], h.[Vendor Invoice No_], h.[Posting Date], l.[Job No_]
FROM [Malla Publicidad$Purch_ Inv_ Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Malla Publicidad$Purch_ Inv_ Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document No_]=h.[No_]
WHERE h.[Vendor Invoice No_] LIKE 'AV26-I%' AND h.[Buy-from Vendor No_]='71'
ORDER BY h.[Posting Date] DESC;
