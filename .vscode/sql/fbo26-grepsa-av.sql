SELECT [No_], [Description] FROM [Grepsa$Job$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_] = 'PR26-I0496';

SELECT h.[No_], h.[Posting Date], l.[Job No_], l.[No_]
FROM [Grepsa$Sales Cr_Memo Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Grepsa$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document No_]=h.[No_]
WHERE h.[No_] LIKE 'AV26-I0051%';

SELECT h.[No_], h.[Document Type], h.[Posting Date], l.[Job No_], l.[No_]
FROM [Grepsa$Sales Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h
JOIN [Grepsa$Sales Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l ON l.[Document Type]=h.[Document Type] AND l.[Document No_]=h.[No_]
WHERE h.[No_] LIKE 'AV26-I0051%';

SELECT COUNT(*) AS JobsMalla FROM [Malla Publicidad$Job$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_] LIKE 'PR26-I0496%';
SELECT COUNT(*) AS JobsGrepsa FROM [Grepsa$Job$437dbf0e-84ff-417a-965d-ed2bb9650972] WHERE [No_] LIKE 'PR26-I0496%';
