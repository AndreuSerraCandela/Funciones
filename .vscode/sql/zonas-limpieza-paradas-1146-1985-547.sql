/*
  Malla Publicidad. No ejecuta nada hasta el COMMIT final.

  Paradas (Emplazamientos."Zona Limpieza"):
    1146  Zona Arenal Alejandro (11) -> Zona Aeropuerto (35)
    1985  Zona FAN (36)              -> Zona Postes Arenal (111)
    547   Zona FAN (36)              -> Zona Aeropuerto (35)

  Tareas: solo Estado 0 Pendiente y 1 En Proceso.
  El número de parada está en User Task.Title ("LIMPIEZA Parada 1146").
  No se tocan finalizadas (2) ni canceladas (3).

  Vista previa (14/10/2026):
    1146  2 pendientes, zona 11
    1985  1 pendiente,  zona 36
    547   4 pendientes, zona 36
*/

USE [Malla2009];
GO

BEGIN TRAN;

/* --- Vista previa: paradas --- */
SELECT e.[Nº Emplazamiento] AS Parada,
       e.[Descripción] AS Nombre,
       e.[Zona Limpieza] AS ZonaActual,
       CASE e.[Nº Emplazamiento]
            WHEN N'1146' THEN 35
            WHEN N'1985' THEN 111
            WHEN N'547'  THEN 35
       END AS ZonaNueva
FROM dbo.[Malla Publicidad$Emplazamientos$4c3e28b8-7fe9-4a33-ad5d-d26cbf8f7765] e
WHERE e.[Nº Emplazamiento] IN (N'1146', N'1985', N'547');

/* --- Vista previa: tareas no finalizadas --- */
SELECT u.ID, u.Title,
       e.[Estado$366ac4b9-199a-4725-a5f2-9bead2fe08b5] AS Estado,
       e.[ZonaLimpieza$366ac4b9-199a-4725-a5f2-9bead2fe08b5] AS ZonaActual,
       CASE
            WHEN RTRIM(u.Title) LIKE N'%Parada 1146' THEN 35
            WHEN RTRIM(u.Title) LIKE N'%Parada 1985' THEN 111
            WHEN RTRIM(u.Title) LIKE N'%Parada 547'  THEN 35
       END AS ZonaNueva
FROM dbo.[Malla Publicidad$User Task$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
JOIN dbo.[Malla Publicidad$User Task$437dbf0e-84ff-417a-965d-ed2bb9650972] u
  ON u.ID = e.ID
WHERE e.[Estado$366ac4b9-199a-4725-a5f2-9bead2fe08b5] IN (0, 1)
  AND (
        RTRIM(u.Title) LIKE N'%Parada 1146'
     OR RTRIM(u.Title) LIKE N'%Parada 1985'
     OR RTRIM(u.Title) LIKE N'%Parada 547'
  );

/* --- Paradas --- */
UPDATE e
   SET e.[Zona Limpieza] = CASE e.[Nº Emplazamiento]
            WHEN N'1146' THEN 35
            WHEN N'1985' THEN 111
            WHEN N'547'  THEN 35
       END
FROM dbo.[Malla Publicidad$Emplazamientos$4c3e28b8-7fe9-4a33-ad5d-d26cbf8f7765] e
WHERE e.[Nº Emplazamiento] IN (N'1146', N'1985', N'547');

/* --- Tareas no finalizadas --- */
UPDATE e
   SET e.[ZonaLimpieza$366ac4b9-199a-4725-a5f2-9bead2fe08b5] =
       CASE
            WHEN RTRIM(u.Title) LIKE N'%Parada 1146' THEN 35
            WHEN RTRIM(u.Title) LIKE N'%Parada 1985' THEN 111
            WHEN RTRIM(u.Title) LIKE N'%Parada 547'  THEN 35
       END
FROM dbo.[Malla Publicidad$User Task$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
JOIN dbo.[Malla Publicidad$User Task$437dbf0e-84ff-417a-965d-ed2bb9650972] u
  ON u.ID = e.ID
WHERE e.[Estado$366ac4b9-199a-4725-a5f2-9bead2fe08b5] IN (0, 1)
  AND (
        RTRIM(u.Title) LIKE N'%Parada 1146'
     OR RTRIM(u.Title) LIKE N'%Parada 1985'
     OR RTRIM(u.Title) LIKE N'%Parada 547'
  );

/* Revisa los SELECT y los @@ROWCOUNT. Si cuadra: COMMIT; si no: ROLLBACK; */
-- COMMIT;
ROLLBACK;
