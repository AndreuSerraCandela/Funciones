SET NOCOUNT ON;
SELECT [No_ Contrato], [Linea No_], [Cantidad], [Precio unitario], [Importe linea], [No_ Borrador]
FROM [Menorca de Publicidad, S_A_$Facturas Propuestas$7a7d3479-e693-4f3d-8336-aac424523182]
WHERE [No_ Contrato] IN ('MHC26-00373','MHC26-00365')
ORDER BY [No_ Contrato], [Linea No_];