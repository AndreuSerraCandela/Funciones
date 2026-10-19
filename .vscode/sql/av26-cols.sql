SELECT name FROM sys.columns
WHERE object_id = (SELECT object_id FROM sys.tables WHERE name = 'Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972$ext')
  AND name LIKE '%proyecto%';

SELECT name FROM sys.columns
WHERE object_id = (SELECT object_id FROM sys.tables WHERE name = 'Malla Publicidad$Job$437dbf0e-84ff-417a-965d-ed2bb9650972')
  AND name LIKE '%Origen%';
