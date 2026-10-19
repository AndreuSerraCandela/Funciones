/*
  Rellena Job."Assigned User ID" (campo 60151, Malla Wave 2.0) en todas las empresas
  con el "Assigned User ID" del contrato (Sales Header, Document Type = Order) del proyecto.

  Relación: Sales Header."Nº Proyecto" (campo 50075, Malla) = Job."No."
  Si un proyecto tiene varios contratos, se toma el de número más alto con usuario asignado.
  Solo se actualizan proyectos sin usuario asignado.

  Prerrequisitos:
  - Publicado Malla Wave 2.0 con el campo 60151 en Job.
  - Debe existir la columna en ...$Job$437dbf...$ext:
      Assigned User ID$7a7d3479-e693-4f3d-8336-aac424523182

  Base típica: Malla2009 (ajustar USE si aplica).
  Para ver qué cambiaría sin actualizar, poner @SoloSimular = 1.
*/

SET NOCOUNT ON;

USE [Malla2009];
GO

DECLARE @SoloSimular bit = 0;

DECLARE @MsAppId    nvarchar(36) = N'437dbf0e-84ff-417a-965d-ed2bb9650972';
DECLARE @MallaAppId nvarchar(36) = N'7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColJobUser sysname = N'Assigned User ID$' + @MallaAppId;
DECLARE @ColProyecto sysname = N'N' + NCHAR(0x00BA) + N' Proyecto$' + @MallaAppId;

DECLARE @CompanyName nvarchar(130);
DECLARE @Comp nvarchar(300);
DECLARE @JobExtTable sysname;
DECLARE @SalesTable sysname;
DECLARE @SalesExtTable sysname;
DECLARE @Sql nvarchar(max);
DECLARE @RowCnt int;
DECLARE @Total int = 0;

DECLARE company_cursor CURSOR LOCAL FAST_FORWARD FOR
    SELECT [Name]
    FROM dbo.[Company]
    ORDER BY [Name];

OPEN company_cursor;
FETCH NEXT FROM company_cursor INTO @CompanyName;

WHILE @@FETCH_STATUS = 0
BEGIN
    SET @Comp = REPLACE(@CompanyName, N']', N']]');
    SET @JobExtTable   = N'[' + @Comp + N'$Job$' + @MsAppId + N'$ext]';
    SET @SalesTable    = N'[' + @Comp + N'$Sales Header$' + @MsAppId + N']';
    SET @SalesExtTable = N'[' + @Comp + N'$Sales Header$' + @MsAppId + N'$ext]';

    IF OBJECT_ID(N'dbo.' + @JobExtTable, N'U') IS NULL
       OR OBJECT_ID(N'dbo.' + @SalesTable, N'U') IS NULL
       OR OBJECT_ID(N'dbo.' + @SalesExtTable, N'U') IS NULL
    BEGIN
        PRINT N'Omitida (sin tablas): ' + @CompanyName;
        FETCH NEXT FROM company_cursor INTO @CompanyName;
        CONTINUE;
    END;

    IF COL_LENGTH(N'dbo.' + @JobExtTable, @ColJobUser) IS NULL
    BEGIN
        RAISERROR(N'Falta la columna %s en %s. Publica Malla con el campo 60151 antes de ejecutar.',
                  16, 1, @ColJobUser, @JobExtTable);
        CLOSE company_cursor;
        DEALLOCATE company_cursor;
        RETURN;
    END;

    SET @Sql = N'
WITH Contratos AS (
    SELECT RTRIM(se.[' + @ColProyecto + N']) AS Proyecto,
           sh.[Assigned User ID] AS Usuario,
           ROW_NUMBER() OVER (PARTITION BY se.[' + @ColProyecto + N'] ORDER BY sh.[No_] DESC) AS rn
      FROM dbo.' + @SalesTable + N' AS sh
      JOIN dbo.' + @SalesExtTable + N' AS se
        ON se.[Document Type] = sh.[Document Type]
       AND se.[No_] = sh.[No_]
     WHERE sh.[Document Type] = 1
       AND sh.[Assigned User ID] <> N''''
       AND se.[' + @ColProyecto + N'] <> N''''
)
' + CASE WHEN @SoloSimular = 1 THEN N'
SELECT @Emp AS Empresa, j.[No_] AS Proyecto, j.[' + @ColJobUser + N'] AS UsuarioActual, c.Usuario AS UsuarioContrato
  FROM dbo.' + @JobExtTable + N' AS j
  JOIN Contratos AS c ON c.Proyecto = j.[No_] AND c.rn = 1
 WHERE j.[' + @ColJobUser + N'] = N'''';'
    ELSE N'
UPDATE j
   SET j.[' + @ColJobUser + N'] = c.Usuario
  FROM dbo.' + @JobExtTable + N' AS j
  JOIN Contratos AS c ON c.Proyecto = j.[No_] AND c.rn = 1
 WHERE j.[' + @ColJobUser + N'] = N'''';'
    END;

    BEGIN TRY
        EXEC sp_executesql @Sql, N'@Emp nvarchar(130)', @Emp = @CompanyName;
        SET @RowCnt = @@ROWCOUNT;
        SET @Total += @RowCnt;
        PRINT N'OK ' + @CompanyName + N': proyectos ' +
              CASE WHEN @SoloSimular = 1 THEN N'a cambiar' ELSE N'actualizados' END +
              N' = ' + CAST(@RowCnt AS nvarchar(20));
    END TRY
    BEGIN CATCH
        PRINT N'ERROR ' + @CompanyName + N': ' + ERROR_MESSAGE();
    END CATCH;

    FETCH NEXT FROM company_cursor INTO @CompanyName;
END;

CLOSE company_cursor;
DEALLOCATE company_cursor;

PRINT N'Terminado. Total: ' + CAST(@Total AS nvarchar(20));
