SET NOCOUNT ON;

-- Buscar en cabeceras compra (borrador abono)
SELECT 'Purch Cr Memo Hdr' AS Src, c.name AS Company
FROM sys.tables t
JOIN sys.schemas s ON t.schema_id = s.schema_id
CROSS APPLY (SELECT REPLACE(t.name, '$Purch_ Cr_ Memo Header$437dbf0e-84ff-417a-965d-ed2bb9650972', '') AS name) c
WHERE t.name LIKE '%Purch_ Cr_ Memo Header$437dbf0e%'
  AND EXISTS (
    SELECT 1 FROM sys.tables t2
    WHERE t2.object_id = t.object_id
  );
