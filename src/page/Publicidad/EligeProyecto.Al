/// <summary>
/// Page Elige Proyecto (ID 50097).
/// </summary>
page 50046 "Elige Proyecto"
{
    SourceTable = "Job Planning Line";
    SourceTableTemporary = true;
    PageType = Card;
    layout
    {
        area(Content)
        {
            part(SubPage; "Asignar Producciones")
            {
                Caption = 'Asignación actual';
                ApplicationArea = ALL;
                Editable = false;
                SubPageLink = "Line No." = FIELD("Line No."),
                            "Job No." = FIELD("Job No.");
            }
        }
    }
    actions
    {
        area(Processing)
        {
            action("Proyecto actual")
            {
                Caption = 'Proyecto actúal';
                Image = Job;
                ApplicationArea = ALL;

                trigger OnAction()
                BEGIN
                    PrepararEmpresaProyectoSoloProduccion();
                    if Empresa <> COMPANYNAME then
                        Error(
                            'El proyecto debe pertenecer a la empresa %1, que es la empresa del recurso de producción %2.',
                            Empresa, Rec."No.");
                    Actual := TRUE;
                    Proyecto := Rec."Job No.";
                END;
            }
            action("Otro Proyecto")
            {
                Caption = 'Otro Proyecto';
                Image = ChangeTo;
                ApplicationArea = ALL;
                trigger OnAction()
                BEGIN
                    Actual := FALSE;
                    PrepararEmpresaProyectoSoloProduccion();
                    MESSAGE('Elija Proyecto');
                    // {if rJob."No."='' THEN BEGIN
                    // //  rJob.SETRANGE(rJob."Creation Date",010115D,311215D);
                    // rJob.FINDFIRST;
                    // rJob.SETRANGE(rJob."Creation Date");
                    // END;
                    // rJob.GET(rJob."No.");
                    // rJob.SETRANGE(rJob."Bill-to Customer No.",rJob."Bill-to Customer No."); }
                    rJob.RESET;
                    rJob.CHANGECOMPANY(Empresa);
                    if Page.RUNMODAL(0, rJob) = ACTION::LookupOK THEN
                        Proyecto := rJob."No.";
                END;
            }
            action(Atras)
            {
                Image = PreviousSet;
                ApplicationArea = ALL;
                Caption = 'Atrás';
                trigger OnAction()
                BEGIN
                    CurrPage.CLOSE;
                END;
            }
            action(Remplazar)
            {
                Caption = 'Remplazar';
                ApplicationArea = ALL;
                trigger OnAction()
                VAR
                    r1003: Record 1003;
                    fList: Page 1007;
                    r1003Otra: Record 1003;
                    rRes: Record Resource;
                    rProduOtra: Record "Produccines Relacionadas";
                    Job: Record Job;
                    Contrato: Record "Sales Header";
                BEGIN
                    Job.Get(Rec."Job No.");
                    If Contrato.Get(Contrato."Document Type"::Order, Job."Nº Contrato") then
                        If Contrato.Estado = Contrato.Estado::Firmado THEN
                            ERROR('No se puede eliminar una producción de un contrato firmado');
                    PrepararEmpresaProyectoSoloProduccion();
                    ValidarProyectoEnEmpresa();
                    Rec.BorrarecursosRelacionados(Rec."Line No.", Rec."Job No.");
                    MESSAGE('Elija las líneas y pulse el boton seleccionar');
                    COMMIT;
                    r1003.RESET;
                    if Empresa <> COMPANYNAME THEN
                        r1003.CHANGECOMPANY(Empresa);
                    rRes.Get(Rec."No.");
                    If Empresa <> COMPANYNAME THEN
                        rRes.Testfield(rRes."Nº En Empresa origen");
                    r1003.SETRANGE(r1003."Job No.", Proyecto);
                    AplicarFiltroFechasProduccion(r1003);
                    if Actual THEN
                        r1003.SETFILTER(r1003."Line No.", '<>%1', Rec."Line No.");
                    CLEAR(fList);
                    fList.SETTABLEVIEW(r1003);
                    fList.LOOKUPMODE := TRUE;
                    if Empresa <> COMPANYNAME THEN
                        fList.CambiaEmpresa(Empresa);

                    fList.RUNMODAL;
                    fList.Devuelvemarcados(r1003);
                    r1003.MARKEDONLY := TRUE;
                    if r1003.FINDFIRST THEN
                        REPEAT
                            if rProdu.GET(Rec."Line No.", Rec."Job No.", r1003."Line No.", r1003."Job No.") THEN rProdu.DELETE;
                            if Empresa <> COMPANYNAME THEN begin
                                rProduOtra.CHANGECOMPANY(Empresa);
                                r1003Otra.SetRange("Job No.", r1003."Job No.");
                                r1003Otra.SetRange("No.", rRes."Nº En Empresa origen");
                                If r1003Otra.FindFirst then
                                    if rProduOtra.GET(r1003Otra."Line No.", r1003Otra."Job No.", r1003."Line No.", r1003."Job No.") THEN rProduOtra.DELETE;

                            end;
                            rProdu.INIT;
                            rProdu."Line No." := Rec."Line No.";
                            rProdu."Job No." := Rec."Job No.";
                            rProdu."No." := Rec."No.";
                            rProdu."Line No.2" := r1003."Line No.";
                            case Rec.Type of
                                Rec.Type::"Activo fijo":
                                    rProdu.Type := rProdu.Type::"Activo Fijo";
                                Rec.Type::Familia:
                                    rProdu.Type := rProdu.Type::Familia;
                                Rec.Type::"G/L Account":
                                    rProdu.Type := rProdu.Type::Cuenta;
                                Rec.Type::Item:
                                    rProdu.Type := rProdu.Type::Producto;
                                Rec.Type::Resource:
                                    rProdu.Type := rProdu.Type::Recurso;
                                Rec.Type::Text:
                                    rProdu.Type := rProdu.Type::Texto;
                            End;
                            rProdu."Job No.2" := r1003."Job No.";
                            case r1003.Type of
                                r1003.Type::"Activo fijo":
                                    rProdu.Type2 := rProdu.Type2::"Activo Fijo";
                                r1003.Type::Familia:
                                    rProdu.Type2 := rProdu.Type2::Familia;
                                r1003.Type::"G/L Account":
                                    rProdu.Type2 := rProdu.Type2::Cuenta;
                                r1003.Type::Item:
                                    rProdu.Type2 := rProdu.Type2::Producto;
                                r1003.Type::Resource:
                                    rProdu.Type2 := rProdu.Type2::Recurso;
                                r1003.Type::Text:
                                    rProdu.Type2 := rProdu.Type2::Texto;
                            End;
                            rProdu."No.2" := r1003."No.";
                            rProdu.Empresa := Empresa;
                            if rRes.GET(r1003."No.") THEN
                                if rRes.Producción THEN
                                    ERROR('Que se supone que desea hacer; Como es posible que asigne\'
                                            + 'producción a un recurso de producción, que sentido tiene !!!!');
                            rProdu.Description := Rec.Description;
                            rProdu."Description 2" := r1003.Description;
                            rProdu.INSERT;
                            If Empresa <> COMPANYNAME THEN begin
                                r1003Otra.SetRange("Job No.", r1003."Job No.");
                                r1003Otra.SetRange("No.", rRes."Nº En Empresa origen");
                                If r1003Otra.FindFirst then begin
                                    rProduOtra := rProdu;
                                    rProduOtra.ChangeCompany(Empresa);
                                    rProduOtra."Job No." := r1003Otra."Job No.";
                                    rProduOtra."Line No." := r1003Otra."Line No.";
                                    rProduOtra."No." := r1003Otra."No.";
                                    rProduOtra.Insert();
                                end;
                            end;
                        UNTIL r1003.NEXT = 0;
                    CurrPage.CLOSE;
                END;
            }

            action(Añadir)
            {
                Image = Add;
                ApplicationArea = ALL;
                Caption = 'Añadir';
                trigger OnAction()
                VAR
                    r1003: Record 1003;
                    r1003Otra: Record 1003;
                    Reserva: Record Reserva;
                    rRes: Record Resource;
                    fList: Page 1007;
                    rProduOtra: Record "Produccines Relacionadas";
                BEGIN
                    PrepararEmpresaProyectoSoloProduccion();
                    ValidarProyectoEnEmpresa();
                    MESSAGE('Elija las líneas y pulse el boton seleccionar');
                    COMMIT;
                    if Empresa <> COMPANYNAME THEN
                        r1003.CHANGECOMPANY(Empresa);
                    rRes.Get(Rec."No.");
                    If Empresa <> COMPANYNAME THEN
                        rRes.Testfield(rRes."Nº En Empresa origen");
                    r1003.RESET;

                    r1003.SETRANGE(r1003."Job No.", Proyecto);
                    AplicarFiltroFechasProduccion(r1003);
                    if Actual THEN
                        r1003.SETFILTER(r1003."Line No.", '<>%1', Rec."Line No.");
                    CLEAR(fList);
                    fList.SETTABLEVIEW(r1003);
                    fList.LOOKUPMODE := TRUE;
                    if Empresa <> COMPANYNAME THEN
                        fList.CambiaEmpresa(Empresa);
                    fList.RUNMODAL;
                    fList.Devuelvemarcados(r1003);
                    r1003.MARKEDONLY := TRUE;
                    if r1003.FINDFIRST THEN
                        REPEAT
                            if rProdu.GET(Rec."Line No.", Rec."Job No.", r1003."Line No.", r1003."Job No.") THEN rProdu.DELETE;
                            if Empresa <> COMPANYNAME THEN begin
                                rProduOtra.CHANGECOMPANY(Empresa);
                                r1003Otra.SetRange("Job No.", r1003."Job No.");
                                r1003Otra.SetRange("No.", rRes."Nº En Empresa origen");
                                If r1003Otra.FindFirst then
                                    if rProduOtra.GET(r1003Otra."Line No.", r1003Otra."Job No.", r1003."Line No.", r1003."Job No.") THEN rProduOtra.DELETE;

                            end;
                            rProdu.INIT;
                            rProdu."Line No." := Rec."Line No.";
                            rProdu."Job No." := Rec."Job No.";
                            rProdu."No." := Rec."No.";
                            rProdu."Line No.2" := r1003."Line No.";
                            case Rec.Type of
                                Rec.Type::"Activo fijo":
                                    rProdu.Type := rProdu.Type::"Activo Fijo";
                                Rec.Type::Familia:
                                    rProdu.Type := rProdu.Type::Familia;
                                Rec.Type::"G/L Account":
                                    rProdu.Type := rProdu.Type::Cuenta;
                                Rec.Type::Item:
                                    rProdu.Type := rProdu.Type::Producto;
                                Rec.Type::Resource:
                                    rProdu.Type := rProdu.Type::Recurso;
                                Rec.Type::Text:
                                    rProdu.Type := rProdu.Type::Texto;
                            End;
                            rProdu."Job No.2" := r1003."Job No.";
                            case r1003.Type of
                                r1003.Type::"Activo fijo":
                                    rProdu.Type2 := rProdu.Type2::"Activo Fijo";
                                r1003.Type::Familia:
                                    rProdu.Type2 := rProdu.Type2::Familia;
                                r1003.Type::"G/L Account":
                                    rProdu.Type2 := rProdu.Type2::Cuenta;
                                r1003.Type::Item:
                                    rProdu.Type2 := rProdu.Type2::Producto;
                                r1003.Type::Resource:
                                    rProdu.Type2 := rProdu.Type2::Recurso;
                                r1003.Type::Text:
                                    rProdu.Type2 := rProdu.Type2::Texto;
                            End;
                            rProdu."Job No.2" := r1003."Job No.";
                            rProdu.Empresa := Empresa;
                            if Empresa <> COMPANYNAME THEN rRes.CHANGECOMPANY(Empresa);
                            if rRes.GET(r1003."No.") THEN
                                if rRes.Producción THEN
                                    ERROR('Que se supone que desea hacer; Como es posible que asigne\'
                                 + 'producción a un recurso de producción, que sentido tiene !!!!!');
                            rProdu.Description := Rec.Description;
                            rProdu."Description 2" := r1003.Description;
                            rProdu."No.2" := r1003."No.";
                            rProdu.INSERT;
                            If Empresa <> COMPANYNAME THEN begin
                                r1003Otra.SetRange("Job No.", r1003."Job No.");
                                r1003Otra.SetRange("No.", rRes."Nº En Empresa origen");
                                If r1003Otra.FindFirst then begin
                                    rProduOtra := rProdu;
                                    rProduOtra.ChangeCompany(Empresa);
                                    rProduOtra."Job No." := r1003Otra."Job No.";
                                    rProduOtra."Line No." := r1003Otra."Line No.";
                                    rProduOtra."No." := r1003Otra."No.";
                                    rProduOtra.Insert();
                                end;
                            end;
                        UNTIL r1003.NEXT = 0;

                    CurrPage.CLOSE;
                END;
            }
            action("Añadir desde reservas")
            {
                Image = Reserve;
                ApplicationArea = ALL;
                Caption = 'Añadir desde reservas';
                ToolTip = 'Muestra las reservas en vigor (fecha final desde hoy), filtradas por el cliente del proyecto, para elegir directamente los recursos a asignar.';
                trigger OnAction()
                begin
                    AnadirDesdeReservas();
                end;
            }
            action(Eliminar)
            {
                Image = Delete;
                ApplicationArea = ALL;
                Caption = 'Eliminar';
                trigger OnAction()
                var
                    ProduccionesRelacionadas: Record "Produccines Relacionadas";
                    Job: Record Job;
                    Contrato: Record "Sales Header";
                BEGIN
                    CurrPage.SubPage.Page.GetRecord(ProduccionesRelacionadas);
                    Job.Get(ProduccionesRelacionadas."Job No.");
                    If Contrato.Get(Contrato."Document Type"::Order, Job."Nº Contrato") then
                        If Contrato.Estado = Contrato.Estado::Firmado THEN
                            ERROR('No se puede eliminar una producción de un contrato firmado');
                    Rec.BorrarecursosRelacionados(ProduccionesRelacionadas."Line No.", ProduccionesRelacionadas."Job No.", ProduccionesRelacionadas."Line No.2", ProduccionesRelacionadas."Job No.2");

                END;
            }
            action("Proyecto otra empresa")
            {
                Image = SwitchCompanies;
                ApplicationArea = ALL;
                Caption = 'Proyecto otra empresa';
                trigger OnAction()
                VAR
                    rEmp: Record 2000000006;
                    Control: Codeunit ControlProcesos;
                BEGIN
                    Actual := FALSE;
                    if Control.EsProyectoSoloProduccion(Rec."Job No.") then begin
                        PrepararEmpresaProyectoSoloProduccion();
                        if Empresa = COMPANYNAME then
                            Error(
                                'El recurso de producción %1 pertenece a la empresa actual. Use "Otro Proyecto".',
                                Rec."No.");
                    end else begin
                        MESSAGE('Elija empresa');
                        if PAGE.RUNMODAL(Page::Companies, rEmp) <> ACTION::LookupOK then
                            exit;
                        Empresa := rEmp.Name;
                    end;

                    MESSAGE('Elija Proyecto');
                    rJob.RESET;
                    rJob.CHANGECOMPANY(Empresa);
                    if Page.RUNMODAL(0, rJob) = ACTION::LookupOK THEN
                        Proyecto := rJob."No.";
                END;
            }
        }
    }
    VAR
        Actual: Boolean;
        rJob: Record 167;
        Proyecto: Code[20];
        rProdu: Record "Produccines Relacionadas";
        rRes: Record 156;
        Empresa: Text[30];

    trigger OnOpenPage()
    BEGIN
        if Proyecto < Rec."Job No." then
            Actual := FALSE;
        if Proyecto = '' then
            Proyecto := Rec."Job No.";
        if Empresa = '' Then
            Empresa := COMPANYNAME;
    END;

    /// <summary>
    /// CargaLinea.
    /// </summary>
    /// <param name="rJobPl">VAR Record "Job Planning Line".</param>
    procedure CargaLinea(var rJobPl: Record "Job Planning Line")
    begin
        Rec := rJobPl;
        if Rec.Insert Then;
    end;
    /// <summary>
    /// CargaLinea.
    /// </summary>
    /// <param name="rJobPl">VAR Record "Job Planning Line".</param>
    /// <param name="tEmpresa">Text.</param>
    /// <param name="Pproyecto">Code[20].</param>
    procedure CargaLinea(var rJobPl: Record "Job Planning Line"; tEmpresa: Text; Pproyecto: Code[20])
    var
        Res: Record Resource;
    begin
        Rec := rJobPl;
        Actual := true;
        if Rec.Insert Then;
        Proyecto := Pproyecto;
        if Proyecto < Rec."Job No." then
            Actual := FALSE;
        Empresa := tEmpresa;
    end;

    local procedure PrepararEmpresaProyectoSoloProduccion()
    var
        Control: Codeunit ControlProcesos;
        RecursoProduccion: Record Resource;
    begin
        if not Control.EsProyectoSoloProduccion(Rec."Job No.") then
            exit;

        if not RecursoProduccion.Get(Rec."No.") then
            Error('No se encuentra el recurso de producción %1 en la empresa %2.', Rec."No.", COMPANYNAME);

        Empresa := COMPANYNAME;
        if RecursoProduccion."Empresa Origen" <> '' then
            Empresa := RecursoProduccion."Empresa Origen";
    end;

    local procedure ValidarProyectoEnEmpresa()
    var
        Control: Codeunit ControlProcesos;
        ProyectoSeleccionado: Record Job;
    begin
        if not Control.EsProyectoSoloProduccion(Rec."Job No.") then
            exit;

        ProyectoSeleccionado.CHANGECOMPANY(Empresa);
        if not ProyectoSeleccionado.Get(Proyecto) then
            Error(
                'El proyecto %1 no existe en la empresa %2, que es la empresa del recurso de producción %3.',
                Proyecto, Empresa, Rec."No.");
    end;

    local procedure AplicarFiltroFechasProduccion(var LineaProyecto: Record "Job Planning Line")
    var
        Control: Codeunit ControlProcesos;
        FechaDesde: Date;
        FechaHasta: Date;
    begin
        if not Control.EsProyectoSoloProduccion(Rec."Job No.") then
            exit;
        if Rec."Planning Date" = 0D then
            exit;

        FechaDesde := CalcDate('<-7D>', Rec."Planning Date");
        if Rec."Fecha Final" = 0D then
            FechaHasta := CalcDate('<+7D>', Rec."Planning Date")
        else
            FechaHasta := CalcDate('<+7D>', Rec."Fecha Final");

        // El periodo del recurso debe solaparse con el de producción,
        // admitiendo una semana de margen a cada lado.
        LineaProyecto.SetFilter("Planning Date", '<=%1', FechaHasta);
        LineaProyecto.SetFilter("Fecha Final", '>=%1', FechaDesde);
    end;

    local procedure AnadirDesdeReservas()
    var
        Job: Record Job;
        Reserva: Record Reserva;
        ReservasVigor: Page "Reservas en Vigor";
        r1003: Record "Job Planning Line";
        rResProduccion: Record Resource;
        Cliente: Code[20];
        Marcadas: Integer;
        SinLinea: Integer;
    begin
        PrepararEmpresaProyectoSoloProduccion();
        rResProduccion.Get(Rec."No.");
        if Empresa <> COMPANYNAME then
            rResProduccion.TestField("Nº En Empresa origen");

        // Por defecto, las reservas del cliente del proyecto de producción. Con otra empresa
        // los códigos de cliente pueden no coincidir, así que se muestran todas.
        if Empresa = COMPANYNAME then
            if Job.Get(Rec."Job No.") then
                Cliente := Job."Bill-to Customer No.";

        Clear(ReservasVigor);
        ReservasVigor.Configurar(Empresa, Cliente);
        ReservasVigor.LookupMode(true);
        if ReservasVigor.RunModal() <> Action::LookupOK then
            exit;

        ReservasVigor.DevuelveSeleccion(Reserva);
        if not Reserva.FindSet() then
            Error('No hay reservas seleccionadas.');

        if Empresa <> COMPANYNAME then
            r1003.ChangeCompany(Empresa);
        repeat
            if Reserva."Nº linea proyecto" = 0 then
                SinLinea += 1
            else
                if r1003.Get(Reserva."Nº Proyecto", Reserva."Cód. tarea", Reserva."Nº linea proyecto") then begin
                    // La propia línea de producción no se relaciona consigo misma.
                    if not ((r1003."Job No." = Rec."Job No.") and (r1003."Line No." = Rec."Line No.")) then
                        if not r1003.Mark() then begin
                            r1003.Mark(true);
                            Marcadas += 1;
                        end;
                end else
                    SinLinea += 1;
        until Reserva.Next() = 0;

        if Marcadas = 0 then
            Error('Ninguna de las reservas seleccionadas tiene una línea de proyecto a la que asignar la producción.');

        AsignarLineasMarcadas(r1003, rResProduccion);

        if SinLinea > 0 then
            Message('%1 reserva(s) seleccionada(s) no tienen línea de proyecto y no se han asignado.', SinLinea);
        CurrPage.CLOSE;
    end;

    /// <summary>
    /// Crea las relaciones de producción para las líneas marcadas. Misma lógica que "Añadir".
    /// </summary>
    local procedure AsignarLineasMarcadas(var r1003: Record "Job Planning Line"; var rRes: Record Resource)
    var
        r1003Otra: Record "Job Planning Line";
        rProduOtra: Record "Produccines Relacionadas";
    begin
        r1003.MARKEDONLY := TRUE;
        if r1003.FINDFIRST THEN
            REPEAT
                if rProdu.GET(Rec."Line No.", Rec."Job No.", r1003."Line No.", r1003."Job No.") THEN rProdu.DELETE;
                if Empresa <> COMPANYNAME THEN begin
                    rProduOtra.CHANGECOMPANY(Empresa);
                    r1003Otra.SetRange("Job No.", r1003."Job No.");
                    r1003Otra.SetRange("No.", rRes."Nº En Empresa origen");
                    If r1003Otra.FindFirst then
                        if rProduOtra.GET(r1003Otra."Line No.", r1003Otra."Job No.", r1003."Line No.", r1003."Job No.") THEN rProduOtra.DELETE;

                end;
                rProdu.INIT;
                rProdu."Line No." := Rec."Line No.";
                rProdu."Job No." := Rec."Job No.";
                rProdu."No." := Rec."No.";
                rProdu."Line No.2" := r1003."Line No.";
                case Rec.Type of
                    Rec.Type::"Activo fijo":
                        rProdu.Type := rProdu.Type::"Activo Fijo";
                    Rec.Type::Familia:
                        rProdu.Type := rProdu.Type::Familia;
                    Rec.Type::"G/L Account":
                        rProdu.Type := rProdu.Type::Cuenta;
                    Rec.Type::Item:
                        rProdu.Type := rProdu.Type::Producto;
                    Rec.Type::Resource:
                        rProdu.Type := rProdu.Type::Recurso;
                    Rec.Type::Text:
                        rProdu.Type := rProdu.Type::Texto;
                End;
                rProdu."Job No.2" := r1003."Job No.";
                case r1003.Type of
                    r1003.Type::"Activo fijo":
                        rProdu.Type2 := rProdu.Type2::"Activo Fijo";
                    r1003.Type::Familia:
                        rProdu.Type2 := rProdu.Type2::Familia;
                    r1003.Type::"G/L Account":
                        rProdu.Type2 := rProdu.Type2::Cuenta;
                    r1003.Type::Item:
                        rProdu.Type2 := rProdu.Type2::Producto;
                    r1003.Type::Resource:
                        rProdu.Type2 := rProdu.Type2::Recurso;
                    r1003.Type::Text:
                        rProdu.Type2 := rProdu.Type2::Texto;
                End;
                rProdu."Job No.2" := r1003."Job No.";
                rProdu.Empresa := Empresa;
                if Empresa <> COMPANYNAME THEN rRes.CHANGECOMPANY(Empresa);
                if rRes.GET(r1003."No.") THEN
                    if rRes.Producción THEN
                        ERROR('Que se supone que desea hacer; Como es posible que asigne\'
                     + 'producción a un recurso de producción, que sentido tiene !!!!!');
                rProdu.Description := Rec.Description;
                rProdu."Description 2" := r1003.Description;
                rProdu."No.2" := r1003."No.";
                rProdu.INSERT;
                If Empresa <> COMPANYNAME THEN begin
                    r1003Otra.SetRange("Job No.", r1003."Job No.");
                    r1003Otra.SetRange("No.", rRes."Nº En Empresa origen");
                    If r1003Otra.FindFirst then begin
                        rProduOtra := rProdu;
                        rProduOtra.ChangeCompany(Empresa);
                        rProduOtra."Job No." := r1003Otra."Job No.";
                        rProduOtra."Line No." := r1003Otra."Line No.";
                        rProduOtra."No." := r1003Otra."No.";
                        rProduOtra.Insert();
                    end;
                end;
            UNTIL r1003.NEXT = 0;
    end;
}