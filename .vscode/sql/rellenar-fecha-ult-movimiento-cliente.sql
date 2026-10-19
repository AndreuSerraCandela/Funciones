/*
  Rellena Customer."Fecha ult movimiento" (campo 50030, almacenado) en todas las empresas.

  Prerrequisitos:
  - Publicado Malla Wave 2.0 >= 2.1.9.1 (FlowField -> Date en tabla ext).
  - Debe existir la columna en ...$Customer$437dbf...$ext:
      Fecha ult movimiento$7a7d3479-e693-4f3d-8336-aac424523182

  Lógica (igual que el antiguo CalcFormula):
    MAX(Posting Date) en G/L Entry
    WHERE Source Type = Customer (1)
      AND Source No_ = cliente
      AND cuenta en 4300..4301 o 4370 (filtro estándar BC por prefijo)

  Ejecutar en ventana de mantenimiento (puede tardar varios minutos).
  Base típica: Malla2009 (ajustar USE si aplica).
*/

SET NOCOUNT ON;

USE [Malla2009];
GO

DECLARE @MsAppId   nvarchar(36) = N'437dbf0e-84ff-417a-965d-ed2bb9650972';
DECLARE @MallaAppId nvarchar(36) = N'7a7d3479-e693-4f3d-8336-aac424523182';
DECLARE @ColFechaUltMov sysname = N'Fecha ult movimiento$7a7d3479-e693-4f3d-8336-aac424523182';

DECLARE @CompanyName nvarchar(130);
DECLARE @CustExtTable sysname;
DECLARE @GLEntryTable sysname;
DECLARE @Sql nvarchar(max);
DECLARE @RowCnt int;
DECLARE @Started datetime2 = sysdatetime();

DECLARE company_cursor CURSOR LOCAL FAST_FORWARD FOR
    SELECT [Name]
    FROM dbo.[Company]
    ORDER BY [Name];

OPEN company_cursor;
FETCH NEXT FROM company_cursor INTO @CompanyName;

WHILE @@FETCH_STATUS = 0
BEGIN
    SET @CustExtTable = N'[' + REPLACE(@CompanyName, N']', N']]') + N'$Customer$' + @MsAppId + N'$ext]';
    SET @GLEntryTable = N'[' + REPLACE(@CompanyName, N']', N']]') + N'$G_L Entry$' + @MsAppId + N']';

    IF OBJECT_ID(N'dbo.' + @CustExtTable, N'U') IS NULL
       OR OBJECT_ID(N'dbo.' + @GLEntryTable, N'U') IS NULL
    BEGIN
        PRINT N'Omitida (sin tablas): ' + @CompanyName;
        FETCH NEXT FROM company_cursor INTO @CompanyName;
        CONTINUE;
    END;

    IF COL_LENGTH(N'dbo.' + @CustExtTable, @ColFechaUltMov) IS NULL
    BEGIN
        RAISERROR(
            N'Falta la columna %s en %s. Publica Malla 2.1.9.1+ antes de ejecutar este script.',
            16, 1, @ColFechaUltMov, @CustExtTable);
        CLOSE company_cursor;
        DEALLOCATE company_cursor;
        RETURN;
    END;

    SET @Sql = N'
UPDATE e
   SET e.[' + @ColFechaUltMov + N'] = COALESCE(g.MaxPostingDate, ''1753-01-01'')
  FROM dbo.' + @CustExtTable + N' AS e
  LEFT JOIN (
        SELECT gl.[Source No_] AS CustomerNo,
               MAX(CAST(gl.[Posting Date] AS date)) AS MaxPostingDate
          FROM dbo.' + @GLEntryTable + N' AS gl
         WHERE gl.[Source Type] = 1
           AND (
                   (gl.[G_L Account No_] >= N''4300'' AND gl.[G_L Account No_] < N''4302'')
                OR (gl.[G_L Account No_] >= N''4370'' AND gl.[G_L Account No_] < N''4371'')
               )
         GROUP BY gl.[Source No_]
       ) AS g ON g.CustomerNo = e.[No_];';

    BEGIN TRY
        EXEC sp_executesql @Sql;
        SET @RowCnt = @@ROWCOUNT;
        PRINT N'OK ' + @CompanyName + N': clientes actualizados en ext = ' + CAST(@RowCnt AS nvarchar(20));
    END TRY
    BEGIN CATCH
        PRINT N'ERROR ' + @CompanyName + N': ' + ERROR_MESSAGE();
    END CATCH;

    FETCH NEXT FROM company_cursor INTO @CompanyName;
END;

CLOSE company_cursor;
DEALLOCATE company_cursor;

PRINT N'Terminado. Duración (s): ' + CAST(DATEDIFF(second, @Started, sysdatetime()) AS nvarchar(20));

-- Comprobación rápida (opcional, una empresa):
-- SELECT TOP 20 e.[No_], e.[Fecha ult movimiento$7a7d3479-e693-4f3d-8336-aac424523182]
--   FROM dbo.[Malla Publicidad$Customer$437dbf0e-84ff-417a-965d-ed2bb9650972$ext] e
--  ORDER BY e.[Fecha ult movimiento$7a7d3479-e693-4f3d-8336-aac424523182] DESC;
