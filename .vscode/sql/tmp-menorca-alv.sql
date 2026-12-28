SET NOCOUNT ON;
SELECT [Document No_], COUNT(*) AS Lineas FROM [Menorca de Publicidad, S_A_$Sales Shipment Line$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE [Document No_] IN ('ALV26-H0108','ALV26-H0109') GROUP BY [Document No_];