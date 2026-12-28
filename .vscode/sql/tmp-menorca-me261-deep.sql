SET NOCOUNT ON;

-- All sales header rows for these nos (any doc type)
SELECT [No_], [Document Type], [Sell-to Customer No_], [Posting Date]
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [No_] IN ('ME261034','ME261037','MHC26-00373','MHC26-00365')
ORDER BY [No_], [Document Type];

-- Contract lines detail
SELECT [Document Type], [Document No_], [Line No_], [Type], [No_], [Description], [Quantity], [Unit Price], [Line Amount]
FROM [Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Document No_] IN ('MHC26-00373','MHC26-00365') AND [Document Type] = 1
ORDER BY [Document No_], [Line No_];

-- Another good borrador same series for compare
SELECT TOP 3 b.[No_], b.[Document Type],
       (SELECT COUNT(*) FROM [Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
        WHERE l.[Document No_]=b.[No_] AND l.[Document Type]=2) AS Lineas
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] b
WHERE b.[Document Type]=2 AND b.[No_] LIKE 'ME26%'
ORDER BY b.[No_] DESC;