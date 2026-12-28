SET NOCOUNT ON;
SELECT [Document Type], [Document No_], [Line No_], [Type], [No_], [Description]
FROM [Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Document No_] IN ('ME261034','ME261037')
ORDER BY [Document Type], [Document No_], [Line No_];

-- Compare header fields with a good borrador ME261061
SELECT h.[No_], h.[Document Type], h.[Shipping No_], h.[Invoice Disc_ Code], h.[Prices Including VAT]
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[No_] IN ('ME261034','ME261037','ME261061') AND h.[Document Type]=2;