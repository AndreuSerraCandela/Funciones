SET NOCOUNT ON;

-- Abono venta AV26-I0051 en Grepsa
SELECT h.[No_], h.[Posting Date], l.[Job No_], l.[No_], le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS LinProy
FROM [Grepsa$Sales Cr_Memo Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Grepsa$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document No_]=h.[No_]
LEFT JOIN [Grepsa$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le ON le.[Document No_]=l.[Document No_] AND le.[Line No_]=l.[Line No_]
WHERE h.[No_] = 'AV26-I0051';

SELECT h.[No_], h.[Document Type], l.[Job No_], le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS LinProy
FROM [Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Grepsa$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
LEFT JOIN [Grepsa$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le ON le.[Document Type]=l.[Document Type] AND le.[Document No_]=l.[Document No_] AND le.[Line No_]=l.[Line No_]
WHERE h.[No_] = 'AV26-I0051';

-- Facturas compra Malla con proyecto PR26-I0496 y mismo recurso / periodo
SELECT h.[No_], h.[Posting Date], h.[Vendor Invoice No_], l.[Line No_], l.[Job No_],
       le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS LinProy, l.[Amount Including VAT]
FROM [Malla Publicidad$Purch_ Inv_ Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
JOIN [Malla Publicidad$Purch_ Inv_ Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h ON h.[No_]=l.[Document No_]
LEFT JOIN [Malla Publicidad$Purch_ Inv_ Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le ON le.[Document No_]=l.[Document No_] AND le.[Line No_]=l.[Line No_]
WHERE l.[Job No_] = 'PR26-I0496' OR le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] = 'PR26-I0496'
ORDER BY h.[Posting Date] DESC;

-- Borradores compra mismo proyecto
SELECT h.[No_], h.[Document Type], l.[Job No_], le.[Linea de proyecto$7a7d3479-e693-4f3d-8336-aac424523182] AS LinProy
FROM [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
JOIN [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h ON h.[Document Type]=l.[Document Type] AND h.[No_]=l.[Document No_]
LEFT JOIN [Malla Publicidad$Purchase Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] le ON le.[Document Type]=l.[Document Type] AND le.[Document No_]=l.[Document No_] AND le.[Line No_]=l.[Line No_]
WHERE l.[Job No_] = 'PR26-I0496' OR le.[Proyecto Origen$7a7d3479-e693-4f3d-8336-aac424523182] = 'PR26-I0496';

-- Proyecto existe?
SELECT [No_], [Description], [Status]
FROM [Malla Publicidad$Job$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [No_] = 'PR26-I0496';
