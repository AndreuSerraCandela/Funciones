SET NOCOUNT ON;
SELECT c.name
FROM sys.columns c
JOIN sys.tables t ON c.object_id = t.object_id
WHERE t.name = 'Menorca de Publicidad, S_A_$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972'
  AND (c.name LIKE '%Ship%' OR c.name LIKE '%Env%' OR c.name LIKE '%Fact%' OR c.name = 'Document Type')
ORDER BY c.name;