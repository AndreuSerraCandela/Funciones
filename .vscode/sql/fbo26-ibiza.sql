SELECT h.[No_], h.[Posting Date], l.[Line No_], l.[Job No_], l.[No_], l.[Amount Including VAT]
FROM [Ibiza Publicidad, S_A_$Sales Cr_Memo Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
JOIN [Ibiza Publicidad, S_A_$Sales Cr_Memo Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h ON h.[No_]=l.[Document No_]
WHERE h.[No_] = 'AV26-I0051';

SELECT TOP 5 h.[No_], h.[Posting Date], l.[Job No_], l.[Amount Including VAT]
FROM [Malla Publicidad$Purch_ Inv_ Line$437dbf0e-84ff-417a-965d-ed2bb9650972] l
JOIN [Malla Publicidad$Purch_ Inv_ Header$437dbf0e-84ff-417a-965d-ed2bb9650972] h ON h.[No_]=l.[Document No_]
WHERE l.[Job No_] = 'PR26-M1736' AND h.[Buy-from Vendor No_]='71'
ORDER BY h.[Posting Date] DESC;
