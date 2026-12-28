SET NOCOUNT ON;
SELECT c.name, t.name AS type_name, c.is_computed
FROM sys.columns c
JOIN sys.types t ON c.user_type_id = t.user_type_id
WHERE c.object_id = OBJECT_ID('Menorca de Publicidad, S_A_$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972')
ORDER BY c.column_id;