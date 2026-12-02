-- Actualizar dimensiones en movimientos 68* (amortización) año 2026 — 29 activos AF
-- Empresa: Malla Publicidad
-- Base: Malla2009 @ 192.168.10.190
-- Tabla mov. contables: Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972
-- Atajos dim. 3/4/5 (PRINCIPAL/ZONA/SOPORTE): Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext
--
-- [Dimension Set ID] en tabla base; Global/Shortcut Dimension 3–5 en $ext si aplica.
-- Destino: [Dimension Set ID] de Dimension Set Entry con tripleta PRINCIPAL/ZONA/SOPORTE
--         de Default Dimension (tabla 5600, ficha del activo).
-- Referencia: FA Ledger solo para parear cada mov. 68 con su amortización.
--
-- SOLO REVISIÓN — no ejecutar sin backup. Sustituir ROLLBACK por COMMIT si procede.

/* --- Vista previa (solo lectura) ---
SELECT fa.[FA No_], fa.[Posting Date], fa.[Document No_],
       fa.[Dimension Set ID] AS dimset_objetivo_fa,
       gl68.[Entry No_] AS mov_68, gl68.[Dimension Set ID] AS dimset_actual_68
FROM [dbo].[Malla Publicidad$FA Ledger Entry$437dbf0e-84ff-417a-965d-ed2bb9650972] fa
INNER JOIN [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972] gl281 ON gl281.[Entry No_] = fa.[G_L Entry No_]
INNER JOIN [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972] gl68 ON gl68.[Document No_] = fa.[Document No_]
  AND gl68.[Posting Date] = fa.[Posting Date]
  AND gl68.[Amount] = -gl281.[Amount]
  AND gl68.[G_L Account No_] LIKE N'68%'
WHERE fa.[FA Posting Type] = 1
  AND fa.[Posting Date] >= '2026-01-01' AND fa.[Posting Date] < '2027-01-01'
  AND fa.[FA No_] LIKE N'AF-%'
ORDER BY fa.[FA No_], fa.[Posting Date];
*/

BEGIN TRANSACTION;

-- FA=AF-00790 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3416704;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416704;

-- FA=AF-00790 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3426317;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426317;

-- FA=AF-00790 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3437231;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437231;

-- FA=AF-00790 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3452249;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452249;

-- FA=AF-00790 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3461174;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461174;

-- FA=AF-00790 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3476686;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476686;

-- FA=AF-00790 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3486766;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486766;

-- FA=AF-00790 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3495007;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495007;

-- FA=AF-00790 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3506679;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506679;

-- FA=AF-00790 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1000 ZONA=0001 SOPORTE=0171 | dimset objetivo=22619 (1000/0001/0171)
--   (FA Ledger tenía dimset=25: 1000/0001/0003)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22619
 WHERE [Entry No_] = 3515854;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1000', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0001', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515854;

-- FA=AF-00794 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3515858;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515858;

-- FA=AF-00797 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3416712;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416712;

-- FA=AF-00797 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3426325;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426325;

-- FA=AF-00797 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3437239;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437239;

-- FA=AF-00797 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3452257;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452257;

-- FA=AF-00797 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3461182;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461182;

-- FA=AF-00797 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3476694;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476694;

-- FA=AF-00797 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3486774;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486774;

-- FA=AF-00797 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3495015;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495015;

-- FA=AF-00797 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3506687;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506687;

-- FA=AF-00797 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0180 SOPORTE=0171 | dimset objetivo=22628 (1020/0180/0171)
--   (FA Ledger tenía dimset=20988: 1020/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22628
 WHERE [Entry No_] = 3515864;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515864;

-- FA=AF-00798 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3416714;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416714;

-- FA=AF-00798 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3426327;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426327;

-- FA=AF-00798 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3437241;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437241;

-- FA=AF-00798 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3452259;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452259;

-- FA=AF-00798 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3461184;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461184;

-- FA=AF-00798 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3476696;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476696;

-- FA=AF-00798 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3486776;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486776;

-- FA=AF-00798 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3495017;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495017;

-- FA=AF-00798 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3506689;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506689;

-- FA=AF-00798 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0180 SOPORTE=0171 | dimset objetivo=22632 (1025/0180/0171)
--   (FA Ledger tenía dimset=20990: 1025/0180/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22632
 WHERE [Entry No_] = 3515866;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0180', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515866;

-- FA=AF-00799 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3416716;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416716;

-- FA=AF-00799 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3426329;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426329;

-- FA=AF-00799 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3437243;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437243;

-- FA=AF-00799 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3452261;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452261;

-- FA=AF-00799 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3461186;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461186;

-- FA=AF-00799 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3476698;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476698;

-- FA=AF-00799 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3486778;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486778;

-- FA=AF-00799 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3495019;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495019;

-- FA=AF-00799 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3506691;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506691;

-- FA=AF-00799 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0181 SOPORTE=0171 | dimset objetivo=22636 (1020/0181/0171)
--   (FA Ledger tenía dimset=20991: 1020/0181/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22636
 WHERE [Entry No_] = 3515868;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0181', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515868;

-- FA=AF-00800 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3416718;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416718;

-- FA=AF-00800 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3426331;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426331;

-- FA=AF-00800 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3437245;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437245;

-- FA=AF-00800 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3452263;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452263;

-- FA=AF-00800 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3461188;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461188;

-- FA=AF-00800 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3476700;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476700;

-- FA=AF-00800 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3486780;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486780;

-- FA=AF-00800 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3495021;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495021;

-- FA=AF-00800 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3506693;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506693;

-- FA=AF-00800 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0182 SOPORTE=0171 | dimset objetivo=22640 (1020/0182/0171)
--   (FA Ledger tenía dimset=20992: 1020/0182/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22640
 WHERE [Entry No_] = 3515870;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0182', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515870;

-- FA=AF-00801 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3416720;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416720;

-- FA=AF-00801 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3426333;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426333;

-- FA=AF-00801 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3437247;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437247;

-- FA=AF-00801 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3452265;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452265;

-- FA=AF-00801 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3461190;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461190;

-- FA=AF-00801 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3476702;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476702;

-- FA=AF-00801 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3486782;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486782;

-- FA=AF-00801 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3495023;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495023;

-- FA=AF-00801 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3506695;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506695;

-- FA=AF-00801 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0183 SOPORTE=0171 | dimset objetivo=22644 (1020/0183/0171)
--   (FA Ledger tenía dimset=20987: 1020/0183/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22644
 WHERE [Entry No_] = 3515872;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0183', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515872;

-- FA=AF-00802 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3416722;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416722;

-- FA=AF-00802 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3426335;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426335;

-- FA=AF-00802 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3437249;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437249;

-- FA=AF-00802 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3452267;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452267;

-- FA=AF-00802 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3461192;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461192;

-- FA=AF-00802 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3476704;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476704;

-- FA=AF-00802 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3486784;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486784;

-- FA=AF-00802 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3495025;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495025;

-- FA=AF-00802 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3506697;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506697;

-- FA=AF-00802 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0184 SOPORTE=0171 | dimset objetivo=22648 (1020/0184/0171)
--   (FA Ledger tenía dimset=20993: 1020/0184/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22648
 WHERE [Entry No_] = 3515874;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0184', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515874;

-- FA=AF-00803 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3416724;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416724;

-- FA=AF-00803 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3426337;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426337;

-- FA=AF-00803 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3437251;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437251;

-- FA=AF-00803 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3452269;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452269;

-- FA=AF-00803 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3461194;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461194;

-- FA=AF-00803 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3476706;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476706;

-- FA=AF-00803 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3486786;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486786;

-- FA=AF-00803 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3495027;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495027;

-- FA=AF-00803 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3506699;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506699;

-- FA=AF-00803 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0185 SOPORTE=0171 | dimset objetivo=22652 (1020/0185/0171)
--   (FA Ledger tenía dimset=20994: 1020/0185/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22652
 WHERE [Entry No_] = 3515876;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0185', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515876;

-- FA=AF-00804 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3416726;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416726;

-- FA=AF-00804 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3426339;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426339;

-- FA=AF-00804 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3437253;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437253;

-- FA=AF-00804 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3452271;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452271;

-- FA=AF-00804 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3461196;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461196;

-- FA=AF-00804 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3476708;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476708;

-- FA=AF-00804 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3486788;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486788;

-- FA=AF-00804 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3495029;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495029;

-- FA=AF-00804 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3506701;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506701;

-- FA=AF-00804 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0186 SOPORTE=0171 | dimset objetivo=22656 (1020/0186/0171)
--   (FA Ledger tenía dimset=20995: 1020/0186/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22656
 WHERE [Entry No_] = 3515878;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0186', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515878;

-- FA=AF-00805 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3416728;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416728;

-- FA=AF-00805 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3426341;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426341;

-- FA=AF-00805 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3437255;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437255;

-- FA=AF-00805 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3452273;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452273;

-- FA=AF-00805 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3461198;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461198;

-- FA=AF-00805 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3476710;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476710;

-- FA=AF-00805 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3486790;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486790;

-- FA=AF-00805 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3495031;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495031;

-- FA=AF-00805 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3506703;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506703;

-- FA=AF-00805 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0187 SOPORTE=0171 | dimset objetivo=22660 (1020/0187/0171)
--   (FA Ledger tenía dimset=20996: 1020/0187/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22660
 WHERE [Entry No_] = 3515880;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0187', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515880;

-- FA=AF-00806 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3416730;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416730;

-- FA=AF-00806 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3426343;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426343;

-- FA=AF-00806 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3437257;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437257;

-- FA=AF-00806 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3452275;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452275;

-- FA=AF-00806 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3461200;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461200;

-- FA=AF-00806 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3476712;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476712;

-- FA=AF-00806 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3486792;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486792;

-- FA=AF-00806 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3495033;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495033;

-- FA=AF-00806 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3506705;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506705;

-- FA=AF-00806 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0188 SOPORTE=0171 | dimset objetivo=22664 (1020/0188/0171)
--   (FA Ledger tenía dimset=20997: 1020/0188/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22664
 WHERE [Entry No_] = 3515882;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0188', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515882;

-- FA=AF-00807 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3416732;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416732;

-- FA=AF-00807 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3426345;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426345;

-- FA=AF-00807 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3437259;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437259;

-- FA=AF-00807 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3452277;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452277;

-- FA=AF-00807 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3461202;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461202;

-- FA=AF-00807 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3476714;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476714;

-- FA=AF-00807 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3486794;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486794;

-- FA=AF-00807 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3495035;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495035;

-- FA=AF-00807 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3506707;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506707;

-- FA=AF-00807 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0189 SOPORTE=0171 | dimset objetivo=22668 (1020/0189/0171)
--   (FA Ledger tenía dimset=20998: 1020/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22668
 WHERE [Entry No_] = 3515884;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515884;

-- FA=AF-00808 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3416734;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416734;

-- FA=AF-00808 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3426347;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426347;

-- FA=AF-00808 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3437261;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437261;

-- FA=AF-00808 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3452279;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452279;

-- FA=AF-00808 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3461204;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461204;

-- FA=AF-00808 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3476716;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476716;

-- FA=AF-00808 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3486796;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486796;

-- FA=AF-00808 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3495037;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495037;

-- FA=AF-00808 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3506709;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506709;

-- FA=AF-00808 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0189 SOPORTE=0171 | dimset objetivo=22672 (1025/0189/0171)
--   (FA Ledger tenía dimset=20999: 1025/0189/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22672
 WHERE [Entry No_] = 3515886;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0189', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515886;

-- FA=AF-00809 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3416736;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416736;

-- FA=AF-00809 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3426349;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426349;

-- FA=AF-00809 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3437263;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437263;

-- FA=AF-00809 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3452281;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452281;

-- FA=AF-00809 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3461206;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461206;

-- FA=AF-00809 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3476718;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476718;

-- FA=AF-00809 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3486798;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486798;

-- FA=AF-00809 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3495039;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495039;

-- FA=AF-00809 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3506711;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506711;

-- FA=AF-00809 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0190 SOPORTE=0171 | dimset objetivo=22676 (1020/0190/0171)
--   (FA Ledger tenía dimset=21000: 1020/0190/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22676
 WHERE [Entry No_] = 3515888;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0190', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515888;

-- FA=AF-00810 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3416738;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416738;

-- FA=AF-00810 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3426351;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426351;

-- FA=AF-00810 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3437265;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437265;

-- FA=AF-00810 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3452283;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452283;

-- FA=AF-00810 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3461208;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461208;

-- FA=AF-00810 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3476720;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476720;

-- FA=AF-00810 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3486800;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486800;

-- FA=AF-00810 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3495041;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495041;

-- FA=AF-00810 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3506713;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506713;

-- FA=AF-00810 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0191 SOPORTE=0171 | dimset objetivo=22680 (1020/0191/0171)
--   (FA Ledger tenía dimset=21001: 1020/0191/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22680
 WHERE [Entry No_] = 3515890;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0191', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515890;

-- FA=AF-00811 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3416740;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416740;

-- FA=AF-00811 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3426353;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426353;

-- FA=AF-00811 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3437267;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437267;

-- FA=AF-00811 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3452285;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452285;

-- FA=AF-00811 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3461210;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461210;

-- FA=AF-00811 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3476722;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476722;

-- FA=AF-00811 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3486802;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486802;

-- FA=AF-00811 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3495043;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495043;

-- FA=AF-00811 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3506715;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506715;

-- FA=AF-00811 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0192 SOPORTE=0171 | dimset objetivo=22684 (1025/0192/0171)
--   (FA Ledger tenía dimset=21002: 1025/0192/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22684
 WHERE [Entry No_] = 3515892;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0192', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515892;

-- FA=AF-00812 | doc=ENERO 2026 | fecha=2026-01-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3416742;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3416742;

-- FA=AF-00812 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3426355;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3426355;

-- FA=AF-00812 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3437269;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3437269;

-- FA=AF-00812 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3452287;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3452287;

-- FA=AF-00812 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3461212;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3461212;

-- FA=AF-00812 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3476724;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3476724;

-- FA=AF-00812 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3486804;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3486804;

-- FA=AF-00812 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3495045;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3495045;

-- FA=AF-00812 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3506717;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3506717;

-- FA=AF-00812 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0193 SOPORTE=0171 | dimset objetivo=22688 (1020/0193/0171)
--   (FA Ledger tenía dimset=21003: 1020/0193/0125)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22688
 WHERE [Entry No_] = 3515894;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0193', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0171'
 WHERE [Entry No_] = 3515894;

-- FA=AF-00815 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0042 SOPORTE=0170 | dimset objetivo=22691 (1025/0042/0170)
--   (FA Ledger tenía dimset=21217: 1025/0042/0011)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22691
 WHERE [Entry No_] = 3506723;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0042', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506723;

-- FA=AF-00815 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0042 SOPORTE=0170 | dimset objetivo=22691 (1025/0042/0170)
--   (FA Ledger tenía dimset=21217: 1025/0042/0011)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22691
 WHERE [Entry No_] = 3515900;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0042', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515900;

-- FA=AF-00816 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3426361;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3426361;

-- FA=AF-00816 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3437275;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3437275;

-- FA=AF-00816 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3452293;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3452293;

-- FA=AF-00816 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3461218;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3461218;

-- FA=AF-00816 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3476730;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3476730;

-- FA=AF-00816 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3486810;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3486810;

-- FA=AF-00816 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3495051;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3495051;

-- FA=AF-00816 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3506725;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506725;

-- FA=AF-00816 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3515902;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515902;

-- FA=AF-00817 | doc=FEBRERO 2026 | fecha=2026-02-28 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3426363;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3426363;

-- FA=AF-00817 | doc=MARZO 2026 | fecha=2026-03-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3437277;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3437277;

-- FA=AF-00817 | doc=ABRIL 2026 | fecha=2026-04-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3452295;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3452295;

-- FA=AF-00817 | doc=MAYO 2026 | fecha=2026-05-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3461220;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3461220;

-- FA=AF-00817 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3476732;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3476732;

-- FA=AF-00817 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3486812;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3486812;

-- FA=AF-00817 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3495053;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3495053;

-- FA=AF-00817 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3506727;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506727;

-- FA=AF-00817 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3515904;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515904;

-- FA=AF-00824 | doc=JUNIO 2026 | fecha=2026-06-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3476742;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3476742;

-- FA=AF-00824 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3486822;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3486822;

-- FA=AF-00824 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3495065;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3495065;

-- FA=AF-00824 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3506739;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506739;

-- FA=AF-00824 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1020 ZONA=0053 SOPORTE=0170 | dimset objetivo=22697 (1020/0053/0170)
--   (FA Ledger tenía dimset=286: 1020/0053/0013)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22697
 WHERE [Entry No_] = 3515916;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1020', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515916;

-- FA=AF-00828 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3486828;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3486828;

-- FA=AF-00828 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3495073;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3495073;

-- FA=AF-00828 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3506747;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506747;

-- FA=AF-00828 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3515924;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515924;

-- FA=AF-00829 | doc=JULIO 2026 | fecha=2026-07-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3486830;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3486830;

-- FA=AF-00829 | doc=AGOSTO 2026 | fecha=2026-08-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3495075;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3495075;

-- FA=AF-00829 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3506749;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506749;

-- FA=AF-00829 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1210 ZONA=0053 SOPORTE=0170 | dimset objetivo=22693 (1210/0053/0170)
--   (FA Ledger tenía dimset=21454: 1210/0053/0012)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22693
 WHERE [Entry No_] = 3515926;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1210', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0053', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515926;

-- FA=AF-00843 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3506755;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506755;

-- FA=AF-00843 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3515934;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515934;

-- FA=AF-00844 | doc=SEPTIEMBRE 2026 | fecha=2026-09-30 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3506757;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3506757;

-- FA=AF-00844 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3515936;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515936;

-- FA=AF-00846 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3515938;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515938;

-- FA=AF-00848 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3515940;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515940;

-- FA=AF-00851 | doc=OCTUBRE 2026 | fecha=2026-10-31 00:00:00 | cuenta 68=681000005
--   Tripleta ficha: PRINCIPAL=1025 ZONA=0210 SOPORTE=0170 | dimset objetivo=22624 (1025/0210/0170)
--   (FA Ledger tenía dimset=22289: 1025/0210/0139)
--   GL68 actual dimset=7805
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972]
   SET [Dimension Set ID] = 22624
 WHERE [Entry No_] = 3515942;
UPDATE [dbo].[Malla Publicidad$G_L Entry$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
   SET [Global Dimension 3 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'1025', [Global Dimension 4 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0210', [Global Dimension 5 Code$7a7d3479-e693-4f3d-8336-aac424523182] = N'0170'
 WHERE [Entry No_] = 3515942;

-- Opcional: revisar antes de COMMIT
-- Movimientos a actualizar: 211
-- Ya correctos: 0
-- Sin pareja 68: 0
-- Sin tripleta en Dimension Set Entry: 0

ROLLBACK TRANSACTION; -- cambiar a COMMIT cuando esté validado
