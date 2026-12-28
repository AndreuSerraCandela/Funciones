SET NOCOUNT ON;

SELECT h.[No_], h.[Document Type], h.[Sell-to Customer Name]
FROM [Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[No_] IN ('ME261034','ME261037','MHC26-00373','MHC26-00365')
ORDER BY h.[No_], h.[Document Type];

SELECT l.[Document Type], l.[Document No_], COUNT(*) AS LineCount
FROM [Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
WHERE l.[Document No_] IN ('ME261034','ME261037','MHC26-00373','MHC26-00365')
GROUP BY l.[Document Type], l.[Document No_]
ORDER BY l.[Document No_], l.[Document Type];