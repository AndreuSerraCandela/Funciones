/*
  Malla Publicidad — copiar Detalle Fechas x Usuario
  origen: GRUPOMALLA\ANDREU.SERRA  (1224 filas en BD al 30/11/2026)
  destino: GRUPOMALLA\FRANCISCO.LLABRES (0 filas)

  Ejecutar en la base BC on-prem (p. ej. Malla2009).
  Revisar conteos antes de COMMIT.
*/

SET NOCOUNT ON;

DECLARE @Origen  nvarchar(132) = N'GRUPOMALLA\ANDREU.SERRA';
DECLARE @Destino nvarchar(132) = N'GRUPOMALLA\FRANCISCO.LLABRES';

BEGIN TRANSACTION;

-- 1) Limpiar destino (hoy vacío; evita PK duplicada si hubiera restos)
DELETE FROM [Malla Publicidad$Detalle Fechas x Usuario$7a7d3479-e693-4f3d-8336-aac424523182]
WHERE Usuario = @Destino;

-- 2) Copiar todas las filas del origen
INSERT INTO [Malla Publicidad$Detalle Fechas x Usuario$7a7d3479-e693-4f3d-8336-aac424523182] (
    Usuario,
    Linea,
    Fecha,
    Fila,
    [Empresa 1],
    [Empresa 2],
    [Empresa 3],
    [Empresa 4],
    [Empresa 5],
    [Empresa 6],
    [Empresa 7],
    [Empresa 8],
    [Empresa 9],
    [Empresa 10],
    [Empresa 11],
    Total,
    [Nombre Esquema],
    Descripcion,
    [Totaling Type],
    [$systemId],
    [$systemCreatedAt],
    [$systemCreatedBy],
    [$systemModifiedAt],
    [$systemModifiedBy]
)
SELECT
    @Destino,
    Linea,
    Fecha,
    Fila,
    [Empresa 1],
    [Empresa 2],
    [Empresa 3],
    [Empresa 4],
    [Empresa 5],
    [Empresa 6],
    [Empresa 7],
    [Empresa 8],
    [Empresa 9],
    [Empresa 10],
    [Empresa 11],
    Total,
    [Nombre Esquema],
    Descripcion,
    [Totaling Type],
    NEWID(),
    SYSDATETIME(),
    [$systemCreatedBy],
    SYSDATETIME(),
    [$systemModifiedBy]
FROM [Malla Publicidad$Detalle Fechas x Usuario$7a7d3479-e693-4f3d-8336-aac424523182]
WHERE Usuario = @Origen;

-- 3) Alinear EsquemaCuentas en User Setup (Francisco lo tiene vacío; Andreu = CASH-FLOW)
UPDATE ext
SET [EsquemaCuentas$7a7d3479-e693-4f3d-8336-aac424523182] =
    (SELECT TOP (1) [EsquemaCuentas$7a7d3479-e693-4f3d-8336-aac424523182]
     FROM [Malla Publicidad$User Setup$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
     WHERE [User ID] = @Origen)
FROM [Malla Publicidad$User Setup$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] AS ext
WHERE ext.[User ID] = @Destino
  AND ISNULL(ext.[EsquemaCuentas$7a7d3479-e693-4f3d-8336-aac424523182], N'') = N'';

-- Verificación
SELECT Usuario, COUNT(*) AS Filas
FROM [Malla Publicidad$Detalle Fechas x Usuario$7a7d3479-e693-4f3d-8336-aac424523182]
WHERE Usuario IN (@Origen, @Destino)
GROUP BY Usuario;

SELECT [User ID],
       [EsquemaCuentas$7a7d3479-e693-4f3d-8336-aac424523182] AS EsquemaCuentas,
       [FiltroFechas$7a7d3479-e693-4f3d-8336-aac424523182] AS FiltroFechas
FROM [Malla Publicidad$User Setup$437dbf0e-84ff-417a-965d-ed2bb9650972$ext]
WHERE [User ID] = @Destino;

-- Si todo cuadra:
COMMIT TRANSACTION;
-- Si no:
-- ROLLBACK TRANSACTION;