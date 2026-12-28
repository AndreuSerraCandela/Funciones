/// <summary>
/// Motor de desglose por número de recursos reservados distintos.
/// Cada recurso tiene peso 1 aunque tenga varias reservas, sin considerar fechas.
/// Para recursos agrupados reparte entre todas las reservas del proyecto cuyo
/// recurso reservado sea del mismo Tipo Recurso, sin depender de Recurso Agrupado
/// ni Linea Agrupado en la reserva.
/// </summary>
codeunit 50006 "Desglose Reservas Simple"
{
    var
        ProyectosRegenerados: List of [Code[20]];
        RepartoProduccionVentaErr: Label 'No se pudo repartir la línea %1 del borrador %2 (n.º factura previsto %3). Recurso de producción %4, n.º línea proyecto %5, proyecto %6. No se encontraron reservas válidas. Revise Producciones relacionadas y las reservas del soporte/proyecto destino.';
        RepartoProduccionVentaOtraEmpErr: Label 'No se pudo repartir la línea %1 del borrador %2 (n.º factura previsto %3).\Recurso %4, proyecto %5.\El recurso se procesa en %6 como %7, proyecto %8, pero no se encontraron reservas válidas en el soporte relacionado.\Revise Producciones relacionadas y las reservas del proyecto destino.';
        RepartoProduccionCompraErr: Label 'No se pudo repartir la línea %1 del documento %2: recurso de producción %3, línea de proyecto %4, proyecto %5. Revise Producciones relacionadas y que existan reservas en el soporte/proyecto destino.';

    /// <summary>
    /// Desglosa líneas temporales de venta en una línea por recurso reservado distinto.
    /// La agrupación por dimensiones la hace después el buffer de contabilización.
    /// </summary>
    procedure DesglosarVenta(
        var LineasOrigen: Record "Sales Invoice Line" temporary;
        var LineasResultado: Record "Sales Invoice Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        CurrencyCode: Code[10]; ProyectoCabecera: Code[20];
        DocumentoBorrador: Code[20])
    var
        LineaOrigen: Record "Sales Invoice Line" temporary;
        EmpresaLinea: Text;
        ProyectoLinea: Code[20];

    begin
        LineasResultado.Reset();
        LineasResultado.DeleteAll();
        Clear(ProyectosRegenerados);

        LineaOrigen.Copy(LineasOrigen, true);
        LineaOrigen.Reset();
        if LineaOrigen.FindSet() then
            repeat
                EmpresaLinea := LineaOrigen."Empresa Origen";
                if EmpresaLinea = '' then
                    EmpresaLinea := EmpresaReservas;
                ProyectoLinea := LineaOrigen."Proyecto Origen";
                if ProyectoLinea = '' then
                    ProyectoLinea := ProyectoCabecera;
                if ProyectoLinea = '' then
                    ProyectoLinea := ProyectoReservas;

                DesglosarLineaVenta(
                    LineaOrigen, LineasResultado, EmpresaLinea,
                    ProyectoCabecera, CurrencyCode, ProyectoLinea, DocumentoBorrador);
            until LineaOrigen.Next() = 0;
    end;

    /// <summary>
    /// Desglosa líneas temporales de compra en una línea por recurso reservado distinto.
    /// La agrupación por dimensiones la hace después el buffer de contabilización.
    /// </summary>
    /// <summary>
    /// Desglosa líneas temporales de albarán de compra (mismo criterio que factura de compra).
    /// </summary>
    procedure DesglosarAlbaranCompra(
        var LineasOrigen: Record "Purch. Rcpt. Line" temporary;
        var LineasResultado: Record "Purch. Rcpt. Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        CurrencyCode: Code[10])
    var
        LineasInvOrigen: Record "Purch. Inv. Line" temporary;
        LineasInvResultado: Record "Purch. Inv. Line" temporary;
    begin
        TransferirRcptLineAInvLine(LineasOrigen, LineasInvOrigen);
        DesglosarCompra(
            LineasInvOrigen, LineasInvResultado,
            EmpresaReservas, ProyectoReservas, CurrencyCode);
        TransferirInvLineARcptLine(LineasInvResultado, LineasResultado);
    end;

    procedure DesglosarCompra(
        var LineasOrigen: Record "Purch. Inv. Line" temporary;
        var LineasResultado: Record "Purch. Inv. Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        CurrencyCode: Code[10])
    var
        LineaOrigen: Record "Purch. Inv. Line" temporary;
        EmpresaLinea: Text;
        ProyectoLinea: Code[20];
    begin
        LineasResultado.Reset();
        LineasResultado.DeleteAll();
        Clear(ProyectosRegenerados);

        LineaOrigen.Copy(LineasOrigen, true);
        LineaOrigen.Reset();
        if LineaOrigen.FindSet() then
            repeat
                EmpresaLinea := LineaOrigen."Empresa Origen";
                if EmpresaLinea = '' then
                    EmpresaLinea := EmpresaReservas;
                ProyectoLinea := LineaOrigen."Proyecto Origen";
                if ProyectoLinea = '' then
                    ProyectoLinea := LineaOrigen."Job No.";
                if ProyectoLinea = '' then
                    ProyectoLinea := ProyectoReservas;
                DesglosarLineaCompra(
                    LineaOrigen, LineasResultado, EmpresaLinea,
                    ProyectoReservas, CurrencyCode, ProyectoLinea);
            until LineaOrigen.Next() = 0;
    end;

    local procedure DesglosarLineaVenta(
        LineaOrigen: Record "Sales Invoice Line" temporary;
        var LineasResultado: Record "Sales Invoice Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        CurrencyCode: Code[10]; ProyectoLineas: Code[20];
        DocumentoBorrador: Code[20])
    var
        TempRecurso: Record Resource temporary;
        EmpresasPorRecurso: Dictionary of [Code[20], Text];
        ProyectosPorRecurso: Dictionary of [Code[20], Code[20]];
        LineaReparto: Record "Sales Invoice Line" temporary;
        NumeroRecursos: Integer;
        NumeroRecurso: Integer;
        AcumUnitPrice: Decimal;
        AcumUnitCostLCY: Decimal;
        AcumLineDiscount: Decimal;
        AcumPmtDiscount: Decimal;
        AcumAmount: Decimal;
        AcumAmountInclVAT: Decimal;
        AcumLineAmount: Decimal;
        AcumInvDiscount: Decimal;
        EmpresaRecurso: Text;
        HuboAgrupado: Boolean;
        EsProduccion: Boolean;
    begin
        if LineaOrigen.Type <> LineaOrigen.Type::Resource then begin
            InsertarLineaVenta(LineaOrigen, LineasResultado);
            exit;
        end;

        CargarRecursosVenta(
            LineaOrigen, EmpresaReservas, ProyectoReservas,
            TempRecurso, EmpresasPorRecurso, ProyectosPorRecurso,
            HuboAgrupado, EsProduccion);
        NumeroRecursos := TempRecurso.Count();
        if NumeroRecursos = 0 Then begin
            CargarRecursosVenta(
                   LineaOrigen, EmpresaReservas, ProyectoLineas,
                   TempRecurso, EmpresasPorRecurso, ProyectosPorRecurso,
                   HuboAgrupado, EsProduccion);
            NumeroRecursos := TempRecurso.Count();
        end;
        if NumeroRecursos = 0 then begin
            ComprobarSinRecursos(
                LineaOrigen."No.", EmpresaReservas, ProyectoReservas);
            if EsProduccion then
                ErrorRepartoProduccionVenta(LineaOrigen, ProyectoReservas, ProyectoLineas, DocumentoBorrador);
            InsertarLineaVenta(LineaOrigen, LineasResultado);
            exit;
        end;

        NumeroRecurso := 0;
        if TempRecurso.FindSet() then
            repeat
                NumeroRecurso += 1;
                EmpresasPorRecurso.Get(TempRecurso."No.", EmpresaRecurso);

                LineaReparto := LineaOrigen;
                // En producción la línea conserva el recurso de producción; el recurso
                // reservado solo sirve para repartir el importe y tomar dimensiones.
                if not EsProduccion then begin
                    LineaReparto."No." := TempRecurso."No.";
                    LineaReparto.Recurso := TempRecurso."No.";
                end;
                LineaReparto."Recurso Agrupado" := HuboAgrupado;
                LineaReparto."Empresa Origen" := '';
                if EmpresaRecurso <> CompanyName then
                    LineaReparto."Empresa Origen" := CopyStr(
                        EmpresaRecurso, 1, MaxStrLen(LineaReparto."Empresa Origen"));
                ProyectosPorRecurso.Get(TempRecurso."No.", LineaReparto."Proyecto Origen");
                AplicarRecursoVenta(
                    LineaReparto, TempRecurso."No.", EmpresaRecurso, EsProduccion);

                RepartirImportesVenta(
                    LineaOrigen, LineaReparto, NumeroRecurso, NumeroRecursos,
                    CurrencyCode, AcumUnitPrice, AcumUnitCostLCY,
                    AcumLineDiscount, AcumPmtDiscount, AcumAmount,
                    AcumAmountInclVAT, AcumLineAmount, AcumInvDiscount);

                InsertarLineaVenta(LineaReparto, LineasResultado);
            until TempRecurso.Next() = 0;
    end;

    local procedure DesglosarLineaCompra(
        LineaOrigen: Record "Purch. Inv. Line" temporary;
        var LineasResultado: Record "Purch. Inv. Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        CurrencyCode: Code[10]; ProyectoLineas: Code[20])
    var
        TempRecurso: Record Resource temporary;
        EmpresasPorRecurso: Dictionary of [Code[20], Text];
        ProyectosPorRecurso: Dictionary of [Code[20], Code[20]];
        LineaReparto: Record "Purch. Inv. Line" temporary;
        NumeroRecursos: Integer;
        NumeroRecurso: Integer;
        AcumDirectUnitCost: Decimal;
        AcumUnitCostLCY: Decimal;
        AcumLineDiscount: Decimal;
        AcumPmtDiscount: Decimal;
        AcumAmount: Decimal;
        AcumAmountInclVAT: Decimal;
        AcumLineAmount: Decimal;
        AcumInvDiscount: Decimal;
        EmpresaRecurso: Text;
        HuboAgrupado: Boolean;
        EsProduccion: Boolean;
    begin
        if not EsLineaRecursoCompra(LineaOrigen) then begin
            InsertarLineaCompra(LineaOrigen, LineasResultado);
            exit;
        end;

        CargarRecursosCompra(
            LineaOrigen, EmpresaReservas, ProyectoReservas,
            TempRecurso, EmpresasPorRecurso, ProyectosPorRecurso,
            HuboAgrupado, EsProduccion);
        NumeroRecursos := TempRecurso.Count();
        if NumeroRecursos = 0 Then begin
            CargarRecursosCompra(
                   LineaOrigen, EmpresaReservas, ProyectoLineas,
                   TempRecurso, EmpresasPorRecurso, ProyectosPorRecurso,
                   HuboAgrupado, EsProduccion);
            NumeroRecursos := TempRecurso.Count();
        end;
        if NumeroRecursos = 0 then begin
            ComprobarSinRecursos(
                LineaOrigen."No.", EmpresaReservas, ProyectoReservas);
            if EsProduccion then
                ErrorRepartoProduccionCompra(LineaOrigen, ProyectoReservas, ProyectoLineas);
            InsertarLineaCompra(LineaOrigen, LineasResultado);
            exit;
        end;

        NumeroRecurso := 0;
        if TempRecurso.FindSet() then
            repeat
                NumeroRecurso += 1;
                EmpresasPorRecurso.Get(TempRecurso."No.", EmpresaRecurso);

                LineaReparto := LineaOrigen;
                // En producción la línea conserva el recurso de producción; el recurso
                // reservado solo sirve para repartir el importe y tomar dimensiones.
                if not EsProduccion then begin
                    LineaReparto."No." := TempRecurso."No.";
                    LineaReparto.Recurso := TempRecurso."No.";
                end;
                LineaReparto."Recurso Agrupado" := HuboAgrupado;
                LineaReparto."Empresa Origen" := '';
                if EmpresaRecurso <> CompanyName then
                    LineaReparto."Empresa Origen" := CopyStr(
                        EmpresaRecurso, 1, MaxStrLen(LineaReparto."Empresa Origen"));
                ProyectosPorRecurso.Get(TempRecurso."No.", LineaReparto."Proyecto Origen");
                AplicarRecursoCompra(
                    LineaReparto, TempRecurso."No.", EmpresaRecurso, EsProduccion);

                RepartirImportesCompra(
                    LineaOrigen, LineaReparto, NumeroRecurso, NumeroRecursos,
                    CurrencyCode, AcumDirectUnitCost, AcumUnitCostLCY,
                    AcumLineDiscount, AcumPmtDiscount, AcumAmount,
                    AcumAmountInclVAT, AcumLineAmount, AcumInvDiscount);

                InsertarLineaCompra(LineaReparto, LineasResultado);
            until TempRecurso.Next() = 0;
    end;

    local procedure CargarRecursosVenta(
        Linea: Record "Sales Invoice Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        var TempRecurso: Record Resource temporary;
        var EmpresasPorRecurso: Dictionary of [Code[20], Text];
        var ProyectosPorRecurso: Dictionary of [Code[20], Code[20]];
        var HuboAgrupado: Boolean;
        var EsProduccion: Boolean)
    var
        TempReserva: Record Reserva temporary;
        EmpresasPorReserva: Dictionary of [Integer, Text];
    begin
        CargarReservasVenta(
            Linea, EmpresaReservas, ProyectoReservas,
            TempReserva, EmpresasPorReserva, HuboAgrupado, EsProduccion);
        ConvertirReservasARecursos(
            TempReserva, EmpresasPorReserva, TempRecurso,
            EmpresasPorRecurso, ProyectosPorRecurso);
    end;

    local procedure CargarRecursosCompra(
        Linea: Record "Purch. Inv. Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        var TempRecurso: Record Resource temporary;
        var EmpresasPorRecurso: Dictionary of [Code[20], Text];
        var ProyectosPorRecurso: Dictionary of [Code[20], Code[20]];
        var HuboAgrupado: Boolean;
        var EsProduccion: Boolean)
    var
        TempReserva: Record Reserva temporary;
        EmpresasPorReserva: Dictionary of [Integer, Text];
    begin
        CargarReservasCompra(
            Linea, EmpresaReservas, ProyectoReservas,
            TempReserva, EmpresasPorReserva, HuboAgrupado, EsProduccion);
        ConvertirReservasARecursos(
            TempReserva, EmpresasPorReserva, TempRecurso,
            EmpresasPorRecurso, ProyectosPorRecurso);
    end;

    local procedure ConvertirReservasARecursos(
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text];
        var TempRecurso: Record Resource temporary;
        var EmpresasPorRecurso: Dictionary of [Code[20], Text];
        var ProyectosPorRecurso: Dictionary of [Code[20], Code[20]])
    var
        Recurso: Record Resource;
        EmpresaRecurso: Text;
    begin
        TempRecurso.Reset();
        TempRecurso.DeleteAll();
        Clear(EmpresasPorRecurso);
        Clear(ProyectosPorRecurso);

        TempReserva.Reset();
        if TempReserva.FindSet() then
            repeat
                // La PK de Resource es No.: varias reservas del mismo recurso
                // se convierten deliberadamente en una única fila y un único peso.
                if not TempRecurso.Get(TempReserva."Nº Recurso") then begin
                    EmpresasPorReserva.Get(
                        TempReserva."Nº Reserva", EmpresaRecurso);
                    Recurso.Reset();
                    Recurso.ChangeCompany(EmpresaRecurso);
                    if not Recurso.Get(TempReserva."Nº Recurso") then
                        Error(
                            'No se encuentra el recurso %1 de la reserva en la empresa %2.',
                            TempReserva."Nº Recurso", EmpresaRecurso);

                    TempRecurso.Init();
                    TempRecurso.TransferFields(Recurso);
                    TempRecurso.Insert();
                    EmpresasPorRecurso.Add(TempRecurso."No.", EmpresaRecurso);
                    ProyectosPorRecurso.Add(
                        TempRecurso."No.", TempReserva."Nº Proyecto");
                end;
            until TempReserva.Next() = 0;
    end;

    local procedure CargarReservasVenta(
        Linea: Record "Sales Invoice Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text];
        var HuboAgrupado: Boolean;
        var EsProduccion: Boolean)
    var
        Recurso: Record Resource;
    begin
        InicializarBufferReservas(TempReserva, EmpresasPorReserva);
        HuboAgrupado := false;
        EsProduccion := false;
        Recurso.ChangeCompany(EmpresaReservas);
        if not Recurso.Get(Linea."No.") then
            exit;

        if Recurso.Producción then begin
            EsProduccion := true;
            RegenerarProduccion(ProyectoReservas);
            CargarReservasProduccion(
                Linea."No Linea proyecto", Linea."No.", ProyectoReservas,
                EmpresaReservas, TempReserva, EmpresasPorReserva, HuboAgrupado);
            exit;
        end;

        if Recurso."Recurso Agrupado" then begin
            HuboAgrupado := true;
            CargarReservasPorTipoRecurso(
                ProyectoReservas, Recurso."Tipo Recurso",
                EmpresaReservas, TempReserva, EmpresasPorReserva);
            exit;
        end;

        CargarReservasRecurso(
            ProyectoReservas, Linea."No.", EmpresaReservas,
            TempReserva, EmpresasPorReserva);
    end;

    local procedure CargarReservasCompra(
        Linea: Record "Purch. Inv. Line" temporary;
        EmpresaReservas: Text;
        ProyectoReservas: Code[20];
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text];
        var HuboAgrupado: Boolean;
        var EsProduccion: Boolean)
    var
        Recurso: Record Resource;
    begin
        InicializarBufferReservas(TempReserva, EmpresasPorReserva);
        HuboAgrupado := false;
        EsProduccion := false;
        Recurso.ChangeCompany(EmpresaReservas);
        if not Recurso.Get(Linea."No.") then
            exit;

        if Recurso.Producción then begin
            EsProduccion := true;
            RegenerarProduccion(ProyectoReservas);
            CargarReservasProduccion(
                Linea."Linea de proyecto", Linea."No.", ProyectoReservas,
                EmpresaReservas, TempReserva, EmpresasPorReserva, HuboAgrupado);
            exit;
        end;

        if Recurso."Recurso Agrupado" then begin
            HuboAgrupado := true;
            CargarReservasPorTipoRecurso(
                ProyectoReservas, Recurso."Tipo Recurso",
                EmpresaReservas, TempReserva, EmpresasPorReserva);
            exit;
        end;

        CargarReservasRecurso(
            ProyectoReservas, Linea."No.", EmpresaReservas,
            TempReserva, EmpresasPorReserva);
    end;

    /// <summary>
    /// Una línea de producción o de recurso agrupado sin recursos que la sostengan
    /// no se puede desglosar: se avisa en vez de dejarla pasar sin desglosar.
    /// </summary>
    local procedure ComprobarSinRecursos(
        NoRecurso: Code[20];
        Empresa: Text;
        Proyecto: Code[20])
    var
        Recurso: Record Resource;
    begin
        Recurso.ChangeCompany(Empresa);
        if not Recurso.Get(NoRecurso) then
            exit;
        if not (Recurso."Recurso Agrupado") then
            exit;

        Error(
            'No hay recursos reservados del mismo tipo para desglosar el recurso %1 ' +
            'en el proyecto %2 de la empresa %3.',
            NoRecurso, Proyecto, Empresa);
    end;

    /// <summary>
    /// Crea las relaciones de producción que falten antes de desglosar, con la misma
    /// asignación automática de la ficha del proyecto. Solo actúa si el proyecto existe
    /// en la empresa actual; esa acción ya resuelve las reservas de la empresa origen.
    /// Las relaciones que ya existen se dejan como están.
    /// </summary>
    local procedure RegenerarProduccion(Proyecto: Code[20])
    var
        ProyectoActual: Record Job;
        ControlProcesos: Codeunit ControlProcesos;
    begin
        if Proyecto = '' then
            exit;
        if not ProyectoActual.Get(Proyecto) then
            exit;
        if ProyectosRegenerados.Contains(Proyecto) then
            exit;

        ProyectosRegenerados.Add(Proyecto);
        ControlProcesos.AsignarProduccionAutomatica(Proyecto);
    end;

    local procedure InicializarBufferReservas(
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text])
    begin
        TempReserva.Reset();
        TempReserva.DeleteAll();
        Clear(EmpresasPorReserva);
    end;

    local procedure CargarReservasProduccion(
        LineaProduccion: Integer;
        RecursoProduccion: Code[20];
        ProyectoProduccion: Code[20];
        EmpresaProduccion: Text;
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text];
        var HuboAgrupado: Boolean)
    var
        Relacion: Record "Produccines Relacionadas";
        Reserva: Record Reserva;
        EmpresaDestino: Text;
    begin
        // El reparto es solo entre las reservas asignadas a esta línea de producción.
        // Nunca se amplía el filtro al resto de reservas del proyecto: si la línea no
        // tiene asignación, ComprobarSinRecursos avisa en vez de repartir de más.
        Relacion.ChangeCompany(EmpresaProduccion);
        Relacion.SetRange("Job No.", ProyectoProduccion);
        Relacion.SetRange("No.", RecursoProduccion);
        if LineaProduccion <> 0 then
            Relacion.SetRange("Line No.", LineaProduccion);
        if not Relacion.FindSet() then
            Relacion.SetRange("Line No.");
        if Relacion.FindSet() then
            repeat
                EmpresaDestino := Relacion.Empresa;
                if EmpresaDestino = '' then
                    EmpresaDestino := EmpresaProduccion;

                Reserva.Reset();
                Reserva.ChangeCompany(EmpresaDestino);
                if Reserva.Get(Relacion."Line No.2") and
                   (Reserva."Nº Proyecto" = Relacion."Job No.2")
                then
                    AgregarReservaBuffer(
                        Reserva, EmpresaDestino, TempReserva, EmpresasPorReserva)
                else
                    CargarDestinoManual(
                        Relacion, EmpresaDestino, TempReserva,
                        EmpresasPorReserva, HuboAgrupado);
            until Relacion.Next() = 0;
    end;

    local procedure CargarDestinoManual(
        Relacion: Record "Produccines Relacionadas";
        EmpresaDestino: Text;
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text];
        var HuboAgrupado: Boolean)
    var
        RecursoDestino: Record Resource;
    begin
        RecursoDestino.ChangeCompany(EmpresaDestino);
        if not RecursoDestino.Get(Relacion."No.2") then
            exit;

        if RecursoDestino."Recurso Agrupado" then begin
            HuboAgrupado := true;
            CargarReservasPorTipoRecurso(
                Relacion."Job No.2", RecursoDestino."Tipo Recurso",
                EmpresaDestino, TempReserva, EmpresasPorReserva);
        end else
            CargarReservasRecurso(
                Relacion."Job No.2", Relacion."No.2", EmpresaDestino,
                TempReserva, EmpresasPorReserva);
    end;

    /// <summary>
    /// Reservas del proyecto cuyo recurso reservado coincide en Tipo Recurso con el
    /// agrupado de la línea. No usa Recurso Agrupado ni Linea Agrupado de la reserva.
    /// </summary>
    local procedure CargarReservasPorTipoRecurso(
        Proyecto: Code[20];
        TipoRecurso: Code[20];
        Empresa: Text;
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text])
    var
        Reserva: Record Reserva;
        RecursoReservado: Record Resource;
    begin
        if (Proyecto = '') or (TipoRecurso = '') then
            exit;

        Reserva.ChangeCompany(Empresa);
        Reserva.SetRange("Nº Proyecto", Proyecto);
        if not Reserva.FindSet() then
            exit;

        RecursoReservado.ChangeCompany(Empresa);
        repeat
            if RecursoReservado.Get(Reserva."Nº Recurso") then
                if (RecursoReservado."Tipo Recurso" = TipoRecurso) and
                   (not RecursoReservado."Recurso Agrupado")
                then
                    AgregarReservaBuffer(
                        Reserva, Empresa, TempReserva, EmpresasPorReserva);
        until Reserva.Next() = 0;
    end;

    local procedure CargarReservasRecurso(
        Proyecto: Code[20];
        NoRecurso: Code[20];
        Empresa: Text;
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text])
    var
        Reserva: Record Reserva;
    begin
        Reserva.ChangeCompany(Empresa);
        Reserva.SetRange("Nº Proyecto", Proyecto);
        Reserva.SetRange("Nº Recurso", NoRecurso);
        if Reserva.FindSet() then
            repeat
                AgregarReservaBuffer(
                    Reserva, Empresa, TempReserva, EmpresasPorReserva);
            until Reserva.Next() = 0;
    end;

    local procedure AgregarReservaBuffer(
        Reserva: Record Reserva;
        Empresa: Text;
        var TempReserva: Record Reserva temporary;
        var EmpresasPorReserva: Dictionary of [Integer, Text])
    var
        NumeroBuffer: Integer;
    begin
        NumeroBuffer := TempReserva.Count() + 1;
        TempReserva.Init();
        TempReserva.TransferFields(Reserva);
        TempReserva."Nº Reserva" := NumeroBuffer;
        TempReserva.Insert();
        EmpresasPorReserva.Add(NumeroBuffer, Empresa);
    end;

    local procedure AplicarRecursoVenta(
        var Linea: Record "Sales Invoice Line" temporary;
        NoRecursoReserva: Code[20];
        EmpresaRecurso: Text;
        ConservarSoporte: Boolean)
    var
        Recurso: Record Resource;
        ControlProcesos: Codeunit ControlProcesos;
    begin
        Recurso.ChangeCompany(EmpresaRecurso);
        if not Recurso.Get(NoRecursoReserva) then
            Error(
                'No se encuentra el recurso %1 en la empresa %2.',
                NoRecursoReserva, EmpresaRecurso);

        // La descripción se hereda de la línea original, como en el desglose anterior.
        Linea."Shortcut Dimension 1 Code" := Recurso."Global Dimension 1 Code";
        Linea."Shortcut Dimension 2 Code" := Recurso."Global Dimension 2 Code";
        Linea."Shortcut Dimension 3 Code" := Recurso."Global Dimension 3 Code";
        Linea."Shortcut Dimension 4 Code" := Recurso."Global Dimension 4 Code";
        // En producción el soporte es el del recurso de producción de la línea.
        if (not ConservarSoporte) or (Linea."Shortcut Dimension 5 Code" = '') then
            Linea."Shortcut Dimension 5 Code" := Recurso."Global Dimension 5 Code";
        Linea."Gen. Prod. Posting Group" :=
            GrupoContableDestino(Recurso."Gen. Prod. Posting Group", EmpresaRecurso);
        Linea."Dimension Set ID" := ControlProcesos.GetDefaultDimID2(
            Linea."Shortcut Dimension 1 Code", Linea."Shortcut Dimension 2 Code",
            Linea."Shortcut Dimension 3 Code", Linea."Shortcut Dimension 4 Code",
            Linea."Shortcut Dimension 5 Code", CompanyName);
    end;

    local procedure AplicarRecursoCompra(
        var Linea: Record "Purch. Inv. Line" temporary;
        NoRecursoReserva: Code[20];
        EmpresaRecurso: Text;
        ConservarSoporte: Boolean)
    var
        Recurso: Record Resource;
        ControlProcesos: Codeunit ControlProcesos;
    begin
        Recurso.ChangeCompany(EmpresaRecurso);
        if not Recurso.Get(NoRecursoReserva) then
            Error(
                'No se encuentra el recurso %1 en la empresa %2.',
                NoRecursoReserva, EmpresaRecurso);

        Linea."Shortcut Dimension 1 Code" := Recurso."Global Dimension 1 Code";
        Linea."Shortcut Dimension 2 Code" := Recurso."Global Dimension 2 Code";
        Linea."Shortcut Dimension 3 Code" := Recurso."Global Dimension 3 Code";
        Linea."Shortcut Dimension 4 Code" := Recurso."Global Dimension 4 Code";
        // En producción el soporte es el del recurso de producción de la línea.
        if (not ConservarSoporte) or (Linea."Shortcut Dimension 5 Code" = '') then
            Linea."Shortcut Dimension 5 Code" := Recurso."Global Dimension 5 Code";
        Linea."Gen. Prod. Posting Group" :=
            GrupoContableDestino(Recurso."Gen. Prod. Posting Group", EmpresaRecurso);
        Linea."Dimension Set ID" := ControlProcesos.GetDefaultDimID2(
            Linea."Shortcut Dimension 1 Code", Linea."Shortcut Dimension 2 Code",
            Linea."Shortcut Dimension 3 Code", Linea."Shortcut Dimension 4 Code",
            Linea."Shortcut Dimension 5 Code", CompanyName);
    end;

    local procedure GrupoContableDestino(
        GrupoOrigen: Code[20];
        EmpresaOrigen: Text): Code[20]
    var
        RelacionGrupo: Record "Relación Grupos";
    begin
        if (EmpresaOrigen = '') or (EmpresaOrigen = CompanyName) then
            exit(GrupoOrigen);

        RelacionGrupo.SetRange("Empresa Origen", EmpresaOrigen);
        RelacionGrupo.SetRange("Grupo Contable Origen", GrupoOrigen);
        RelacionGrupo.SetRange("Empresa Destino", CompanyName);
        if RelacionGrupo.FindFirst() then
            exit(RelacionGrupo."Grupo Contable Destino");

        exit(GrupoOrigen);
    end;

    local procedure RepartirImportesVenta(
        Origen: Record "Sales Invoice Line" temporary;
        var Destino: Record "Sales Invoice Line" temporary;
        Numero: Integer;
        Total: Integer;
        CurrencyCode: Code[10];
        var AcumUnitPrice: Decimal;
        var AcumUnitCostLCY: Decimal;
        var AcumLineDiscount: Decimal;
        var AcumPmtDiscount: Decimal;
        var AcumAmount: Decimal;
        var AcumAmountInclVAT: Decimal;
        var AcumLineAmount: Decimal;
        var AcumInvDiscount: Decimal)
    begin
        Destino."Unit Price" := Parte(
            Origen."Unit Price", Numero, Total, true, CurrencyCode, AcumUnitPrice);
        Destino."Unit Cost (LCY)" := Parte(
            Origen."Unit Cost (LCY)", Numero, Total, true, CurrencyCode, AcumUnitCostLCY);
        Destino."Line Discount Amount" := Parte(
            Origen."Line Discount Amount", Numero, Total, false, CurrencyCode, AcumLineDiscount);
        Destino."Pmt. Discount Amount" := Parte(
            Origen."Pmt. Discount Amount", Numero, Total, false, CurrencyCode, AcumPmtDiscount);
        Destino.Amount := Parte(
            Origen.Amount, Numero, Total, false, CurrencyCode, AcumAmount);
        Destino."Amount Including VAT" := Parte(
            Origen."Amount Including VAT", Numero, Total, false, CurrencyCode, AcumAmountInclVAT);
        Destino."Line Amount" := Parte(
            Origen."Line Amount", Numero, Total, false, CurrencyCode, AcumLineAmount);
        Destino."Inv. Discount Amount" := Parte(
            Origen."Inv. Discount Amount", Numero, Total, false, CurrencyCode, AcumInvDiscount);
    end;

    local procedure RepartirImportesCompra(
        Origen: Record "Purch. Inv. Line" temporary;
        var Destino: Record "Purch. Inv. Line" temporary;
        Numero: Integer;
        Total: Integer;
        CurrencyCode: Code[10];
        var AcumDirectUnitCost: Decimal;
        var AcumUnitCostLCY: Decimal;
        var AcumLineDiscount: Decimal;
        var AcumPmtDiscount: Decimal;
        var AcumAmount: Decimal;
        var AcumAmountInclVAT: Decimal;
        var AcumLineAmount: Decimal;
        var AcumInvDiscount: Decimal)
    begin
        Destino."Direct Unit Cost" := Parte(
            Origen."Direct Unit Cost", Numero, Total, true, CurrencyCode, AcumDirectUnitCost);
        Destino."Unit Cost (LCY)" := Parte(
            Origen."Unit Cost (LCY)", Numero, Total, true, CurrencyCode, AcumUnitCostLCY);
        Destino."Line Discount Amount" := Parte(
            Origen."Line Discount Amount", Numero, Total, false, CurrencyCode, AcumLineDiscount);
        Destino."Pmt. Discount Amount" := Parte(
            Origen."Pmt. Discount Amount", Numero, Total, false, CurrencyCode, AcumPmtDiscount);
        Destino.Amount := Parte(
            Origen.Amount, Numero, Total, false, CurrencyCode, AcumAmount);
        Destino."Amount Including VAT" := Parte(
            Origen."Amount Including VAT", Numero, Total, false, CurrencyCode, AcumAmountInclVAT);
        Destino."Line Amount" := Parte(
            Origen."Line Amount", Numero, Total, false, CurrencyCode, AcumLineAmount);
        Destino."Inv. Discount Amount" := Parte(
            Origen."Inv. Discount Amount", Numero, Total, false, CurrencyCode, AcumInvDiscount);
    end;

    local procedure Parte(
        Importe: Decimal;
        Numero: Integer;
        Total: Integer;
        EsImporteUnitario: Boolean;
        CurrencyCode: Code[10];
        var Acumulado: Decimal): Decimal
    var
        Resultado: Decimal;
    begin
        if Numero = Total then
            Resultado := Importe - Acumulado
        else
            Resultado := Redondear(
                Importe / Total, EsImporteUnitario, CurrencyCode);

        Acumulado += Resultado;
        exit(Resultado);
    end;

    local procedure Redondear(
        Importe: Decimal;
        EsImporteUnitario: Boolean;
        CurrencyCode: Code[10]): Decimal
    var
        Currency: Record Currency;
    begin
        if CurrencyCode = '' then
            Currency.InitRoundingPrecision()
        else
            Currency.Get(CurrencyCode);

        if EsImporteUnitario then
            exit(Round(Importe, Currency."Unit-Amount Rounding Precision"));

        exit(Round(Importe, Currency."Amount Rounding Precision"));
    end;

    local procedure InsertarLineaVenta(
        Linea: Record "Sales Invoice Line" temporary;
        var Resultado: Record "Sales Invoice Line" temporary)
    begin
        // Una línea por recurso. La agrupación por dimensiones la sigue haciendo
        // el buffer de contabilización, igual que en el desglose original: el
        // albarán debe mostrar todos los recursos por separado.
        Resultado.Reset();
        Linea."Line No." := SiguienteLineaVenta(Resultado, Linea."Document No.");
        Resultado := Linea;
        Resultado.Insert();
        Resultado.Reset();
    end;

    local procedure EsLineaRecursoCompra(Linea: Record "Purch. Inv. Line" temporary): Boolean
    begin
        if Linea.Type = Linea.Type::Resource then
            exit(true);
        // Cuenta, producto, etc. no son recurso aunque ContAlb rellene Recurso:=No.
        if Linea.Type in [
            Linea.Type::"G/L Account",
            Linea.Type::Item,
            Linea.Type::"Fixed Asset",
            Linea.Type::"Charge (Item)"]
        then
            exit(false);
        exit(Linea.Recurso <> '');
    end;

    local procedure NormalizarLineaRecursoCompra(var Linea: Record "Purch. Inv. Line" temporary)
    begin
        if Linea.Type = Linea.Type::Resource then
            exit;
        // Solo normalizar líneas "huérfanas" (Type en blanco + Recurso), típicas de reparto interempresa.
        // No convertir G/L Account/Item a Resource: provoca CompruebaDimensionEnBlanco sobre nº de cuenta.
        if Linea.Type <> Linea.Type::" " then
            exit;
        if Linea.Recurso = '' then
            exit;
        if Linea."No." = '' then
            Linea."No." := Linea.Recurso;
        Linea.Type := Linea.Type::Resource;
    end;

    local procedure InsertarLineaCompra(
        Linea: Record "Purch. Inv. Line" temporary;
        var Resultado: Record "Purch. Inv. Line" temporary)
    begin
        Resultado.Reset();
        Linea."Line No." := SiguienteLineaCompra(Resultado, Linea."Document No.");
        Resultado := Linea;
        Resultado.Insert();
        Resultado.Reset();
    end;

    local procedure SiguienteLineaVenta(
        var Resultado: Record "Sales Invoice Line" temporary;
        Documento: Code[20]): Integer
    begin
        Resultado.Reset();
        Resultado.SetRange("Document No.", Documento);
        if Resultado.FindLast() then
            exit(Resultado."Line No." + 10000);
        exit(10000);
    end;

    local procedure SiguienteLineaCompra(
        var Resultado: Record "Purch. Inv. Line" temporary;
        Documento: Code[20]): Integer
    begin
        Resultado.Reset();
        Resultado.SetRange("Document No.", Documento);
        if Resultado.FindLast() then
            exit(Resultado."Line No." + 10000);
        exit(10000);
    end;

    local procedure ErrorRepartoProduccionVenta(
        Linea: Record "Sales Invoice Line" temporary;
        ProyectoCabecera: Code[20];
        ProyectoLinea: Code[20];
        DocumentoBorrador: Code[20])
    var
        Proyecto: Code[20];
        ProyectoDestino: Code[20];
        RecursoVisible: Code[20];
    begin
        Proyecto := Linea."Job No.";
        if Proyecto = '' then
            Proyecto := ProyectoCabecera;
        if Proyecto = '' then
            Proyecto := ProyectoLinea;
        ProyectoDestino := Linea."Proyecto Origen";
        if ProyectoDestino = '' then
            ProyectoDestino := ProyectoLinea;
        RecursoVisible := RecursoVisibleEnEmpresaActual(Linea);
        if (Linea."Empresa Origen" <> '') and (RecursoVisible <> Linea."No.") then
            Error(
                RepartoProduccionVentaOtraEmpErr,
                Linea."Line No.", DocumentoBorrador, Linea."Document No.",
                RecursoVisible, Proyecto,
                Linea."Empresa Origen", Linea."No.", ProyectoDestino);
        Error(
            RepartoProduccionVentaErr,
            Linea."Line No.", DocumentoBorrador, Linea."Document No.",
            Linea."No.", Linea."No Linea proyecto", Proyecto);
    end;

    local procedure RecursoVisibleEnEmpresaActual(Linea: Record "Sales Invoice Line" temporary): Code[20]
    var
        Recurso: Record Resource;
    begin
        if Linea."Empresa Origen" = '' then
            exit(Linea."No.");
        Recurso.SetRange("Empresa Origen", Linea."Empresa Origen");
        Recurso.SetRange("Nº En Empresa origen", Linea."No.");
        if Recurso.FindFirst() then
            exit(Recurso."No.");
        exit(Linea."No.");
    end;

    local procedure TransferirRcptLineAInvLine(
        var RcptOrigen: Record "Purch. Rcpt. Line" temporary;
        var InvDestino: Record "Purch. Inv. Line" temporary)
    var
        RcptLinea: Record "Purch. Rcpt. Line" temporary;
    begin
        InvDestino.Reset();
        InvDestino.DeleteAll();
        RcptLinea.Copy(RcptOrigen, true);
        RcptLinea.Reset();
        if RcptLinea.FindSet() then
            repeat
                InvDestino.Init();
                InvDestino.TransferFields(RcptLinea);
                InvDestino."Linea de proyecto" := RcptLinea."Linea de proyecto";
                InvDestino.Recurso := RcptLinea.Recurso;
                NormalizarLineaRecursoCompra(InvDestino);
                InvDestino.Quantity := RcptLinea.Quantity;
                if (InvDestino.Quantity = 0) and (RcptLinea."Qty. Rcd. Not Invoiced" <> 0) then
                    if not (RcptLinea.Type in [RcptLinea.Type::Resource, RcptLinea.Type::Item]) then
                        InvDestino.Quantity := RcptLinea."Qty. Rcd. Not Invoiced";
                // Purch. Inv. Line no tiene Qty. Rcd. Not Invoiced. Se guarda aquí
                // para que descontabilizar no tome la cantidad total como pendiente.
                InvDestino."Qty. per Unit of Measure" := RcptLinea."Qty. Rcd. Not Invoiced";
                // En albarán Amount/Line Amount son extensión (otros IDs); TransferFields no los
                // lleva a Purch. Inv. Line (estándar). Sin esto el desglose reparte 0 € y al
                // contabilizar se duplica el importe con la línea de redondeo.
                CopiarImportesRcptAInv(RcptLinea, InvDestino);
                InvDestino.Insert();
            until RcptLinea.Next() = 0;
    end;

    local procedure TransferirInvLineARcptLine(
        var InvOrigen: Record "Purch. Inv. Line" temporary;
        var RcptDestino: Record "Purch. Rcpt. Line" temporary)
    var
        InvLinea: Record "Purch. Inv. Line" temporary;
    begin
        RcptDestino.Reset();
        RcptDestino.DeleteAll();
        InvLinea.Copy(InvOrigen, true);
        InvLinea.Reset();
        if InvLinea.FindSet() then
            repeat
                RcptDestino.Init();
                RcptDestino.TransferFields(InvLinea);
                RcptDestino."Linea de proyecto" := InvLinea."Linea de proyecto";
                RcptDestino.Recurso := InvLinea.Recurso;
                RcptDestino."Qty. Rcd. Not Invoiced" := InvLinea."Qty. per Unit of Measure";
                if RcptDestino.Quantity = 0 then
                    RcptDestino.Quantity := InvLinea.Quantity;
                CopiarImportesInvARcpt(InvLinea, RcptDestino);
                RcptDestino.Insert();
            until InvLinea.Next() = 0;
    end;

    local procedure CopiarImportesRcptAInv(
        RcptLinea: Record "Purch. Rcpt. Line" temporary;
        var InvDestino: Record "Purch. Inv. Line" temporary)
    begin
        InvDestino."Line Discount Amount" := RcptLinea."Line Discount Amount";
        InvDestino."Line Amount" := RcptLinea."Line Amount";
        InvDestino.Amount := RcptLinea.Amount;
        InvDestino."Amount Including VAT" := RcptLinea."Amount Including VAT";
        if (InvDestino.Amount = 0) and (InvDestino.Quantity <> 0) and (InvDestino."Direct Unit Cost" <> 0) then begin
            InvDestino."Line Amount" :=
                InvDestino.Quantity * InvDestino."Direct Unit Cost" *
                (1 - InvDestino."Line Discount %" / 100);
            InvDestino."Line Discount Amount" :=
                InvDestino.Quantity * InvDestino."Direct Unit Cost" *
                (InvDestino."Line Discount %" / 100);
            InvDestino.Amount := InvDestino."Line Amount";
            InvDestino."Amount Including VAT" :=
                InvDestino."Line Amount" * (1 + InvDestino."VAT %" / 100);
        end;
    end;

    local procedure CopiarImportesInvARcpt(
        InvLinea: Record "Purch. Inv. Line" temporary;
        var RcptDestino: Record "Purch. Rcpt. Line" temporary)
    begin
        RcptDestino."Line Discount Amount" := InvLinea."Line Discount Amount";
        RcptDestino."Line Amount" := InvLinea."Line Amount";
        RcptDestino.Amount := InvLinea.Amount;
        RcptDestino."Amount Including VAT" := InvLinea."Amount Including VAT";
    end;

    local procedure ErrorRepartoProduccionCompra(
        Linea: Record "Purch. Inv. Line" temporary;
        ProyectoCabecera: Code[20];
        ProyectoLinea: Code[20])
    var
        Proyecto: Code[20];
    begin
        Proyecto := ProyectoCabecera;
        if Proyecto = '' then
            Proyecto := ProyectoLinea;
        if Proyecto = '' then
            Proyecto := Linea."Job No.";
        Error(
            RepartoProduccionCompraErr,
            Linea."Line No.", Linea."Document No.", Linea."No.",
            Linea."Linea de proyecto", Proyecto);
    end;
}