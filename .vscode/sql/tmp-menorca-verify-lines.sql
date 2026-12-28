SET NOCOUNT ON;
SELECT 'CONTRATO' AS Origen, [Document No_], [Line No_], [No_], [Quantity], [Unit Price], [Line Amount], [Qty_ to Invoice]
FROM [Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972]
WHERE ([Document Type]=1 AND [Document No_] IN ('MHC26-00373','MHC26-00365'))
   OR ([Document Type]=2 AND [Document No_] IN ('ME261034','ME261037'))
ORDER BY [Document No_], [Document Type], [Line No_];