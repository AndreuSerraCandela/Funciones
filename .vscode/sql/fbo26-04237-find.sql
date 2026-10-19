SET NOCOUNT ON;

DECLARE @doc nvarchar(30) = N'FBO26-04237';

SELECT 'Purchase Header' AS T, 'Malla Publicidad' AS Co, h.[Document Type], h.[No_], h.[Buy-from Vendor No_], h.[Posting Date]
FROM [Malla Publicidad$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[No_] = @doc;

SELECT 'Purchase Header' AS T, 'Grepsa' AS Co, h.[Document Type], h.[No_], h.[Buy-from Vendor No_], h.[Posting Date]
FROM [Grepsa$Purchase Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[No_] = @doc;

SELECT 'Purch Cr Memo Hdr' AS T, 'Malla Publicidad' AS Co, h.[No_], h.[Buy-from Vendor No_], h.[Posting Date], h.[Vendor Cr_ Memo No_]
FROM [Malla Publicidad$Purch_ Cr_ Memo Hdr_$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[No_] = @doc;

SELECT 'Purch Cr Memo Hdr' AS T, 'Grepsa' AS Co, h.[No_], h.[Buy-from Vendor No_], h.[Posting Date], h.[Vendor Cr_ Memo No_]
FROM [Grepsa$Purch_ Cr_ Memo Hdr_$437dbf0e-84ff-417a-965d-ed2bb9650972] h
WHERE h.[No_] = @doc;
