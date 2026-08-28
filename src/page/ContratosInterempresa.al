/// <summary>
/// Page Contratos Interempresa (ID 50087).
/// Lista temporal con los contratos de venta relacionados en otras empresas del grupo.
/// </summary>
page 50087 "Contratos Interempresa"
{
    Caption = 'Contratos en otras empresas';
    PageType = List;
    SourceTable = "Sales Header";
    SourceTableTemporary = true;
    Editable = false;
    UsageCategory = None;
    ApplicationArea = All;

    layout
    {
        area(content)
        {
            repeater(Contratos)
            {
                field("Empresa Origen Alb"; Rec."Empresa Origen Alb")
                {
                    ApplicationArea = All;
                    Caption = 'Empresa';
                    ToolTip = 'Empresa del grupo en la que está el contrato.';

                    trigger OnDrillDown()
                    begin
                        AbrirContratoEmpresa();
                    end;
                }
                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                    Caption = 'Nº contrato';
                    ToolTip = 'Número del contrato en la otra empresa.';

                    trigger OnDrillDown()
                    begin
                        AbrirContratoEmpresa();
                    end;
                }
                field("Sell-to Customer Name"; Rec."Sell-to Customer Name")
                {
                    ApplicationArea = All;
                    ToolTip = 'Cliente del contrato.';
                }
                field("Nº Proyecto"; Rec."Nº Proyecto")
                {
                    ApplicationArea = All;
                    ToolTip = 'Proyecto asociado al contrato en la otra empresa.';
                }
                field(ProyectoEmpresaOrigen; ProyectoEmpresaOrigen)
                {
                    ApplicationArea = All;
                    Caption = 'Proyecto en empresa Origen';
                    ToolTip = 'Proyecto en la empresa origen. Pulse para abrir el contrato asociado en esa empresa.';

                    trigger OnDrillDown()
                    begin
                        AbrirContratoEmpresaOrigen();
                    end;
                }
                field("Fecha inicial proyecto"; Rec."Fecha inicial proyecto")
                {
                    ApplicationArea = All;
                    ToolTip = 'Fecha inicial del proyecto del contrato.';
                }
                field("Fecha fin proyecto"; Rec."Fecha fin proyecto")
                {
                    ApplicationArea = All;
                    ToolTip = 'Fecha final del proyecto del contrato.';
                }
                field(Estado; Rec.Estado)
                {
                    ApplicationArea = All;
                    ToolTip = 'Estado del contrato.';
                }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(AbrirContrato)
            {
                ApplicationArea = All;
                Caption = 'Abrir contrato';
                Image = Sales;
                Scope = Repeater;
                ToolTip = 'Abre la ficha del contrato en la empresa correspondiente.';

                trigger OnAction()
                begin
                    AbrirContratoEmpresa();
                end;
            }
        }
        area(Promoted)
        {
            group(Category_Process)
            {
                actionref(AbrirContrato_Promoted; AbrirContrato) { }
            }
        }
    }

    /// <summary>
    /// Carga en la página los contratos localizados previamente.
    /// </summary>
    /// <param name="TempContratoInter">Temporal con los contratos a mostrar.</param>
    procedure CargarContratos(var TempContratoInter: Record "Sales Header" temporary)
    begin
        Rec.Reset();
        Rec.DeleteAll();
        if TempContratoInter.FindSet() then
            repeat
                Rec := TempContratoInter;
                if Rec.Insert() then;
            until TempContratoInter.Next() = 0;
        if Rec.FindFirst() then;
    end;

    local procedure AbrirContratoEmpresa()
    var
        ContratoDestino: Record "Sales Header";
        RecRef: RecordRef;
        Url: Text;
    begin
        if Rec."Empresa Origen Alb" = '' then
            exit;

        ContratoDestino.ChangeCompany(Rec."Empresa Origen Alb");
        if not ContratoDestino.Get(Rec."Document Type", Rec."No.") then
            Error(
                'No se encuentra el contrato %1 en la empresa %2.',
                Rec."No.", Rec."Empresa Origen Alb");

        ContratoDestino.SetRecFilter();
        RecRef.GetTable(ContratoDestino);

        Url := GetUrl(
            ClientType::Current,
            Rec."Empresa Origen Alb",
            ObjectType::Page,
            Page::"Ficha Contrato Venta",
            RecRef,
            true);

        Hyperlink(Url);
    end;

    trigger OnAfterGetRecord()
    var
        JobEnEmpresa: Record Job;
    begin
        ProyectoEmpresaOrigen := '';
        if (Rec."Empresa Origen Alb" = '') or (Rec."Nº Proyecto" = '') then
            exit;

        JobEnEmpresa.ChangeCompany(Rec."Empresa Origen Alb");
        if JobEnEmpresa.Get(Rec."Nº Proyecto") then
            ProyectoEmpresaOrigen := JobEnEmpresa."Proyecto en empresa Origen";
    end;

    local procedure AbrirContratoEmpresaOrigen()
    var
        JobEnEmpresa: Record Job;
        ContratoOrigen: Record "Sales Header";
        RecRef: RecordRef;
        EmpresaOrigen: Text[30];
        Url: Text;
    begin
        if Rec."Empresa Origen Alb" = '' then
            exit;
        if Rec."Nº Proyecto" = '' then
            exit;

        JobEnEmpresa.ChangeCompany(Rec."Empresa Origen Alb");
        if not JobEnEmpresa.Get(Rec."Nº Proyecto") then
            exit;
        if (JobEnEmpresa."Proyecto en empresa Origen" = '') or (JobEnEmpresa."Empresa Origen" = '') then
            exit;

        EmpresaOrigen := JobEnEmpresa."Empresa Origen";
        ContratoOrigen.ChangeCompany(EmpresaOrigen);
        ContratoOrigen.SetRange("Document Type", ContratoOrigen."Document Type"::Order);
        ContratoOrigen.SetRange("Nº Proyecto", JobEnEmpresa."Proyecto en empresa Origen");
        if not ContratoOrigen.FindFirst() then
            Error(
                'No se encuentra el contrato del proyecto %1 en la empresa %2.',
                JobEnEmpresa."Proyecto en empresa Origen", EmpresaOrigen);

        ContratoOrigen.SetRecFilter();
        RecRef.GetTable(ContratoOrigen);

        Url := GetUrl(
            ClientType::Current,
            EmpresaOrigen,
            ObjectType::Page,
            Page::"Ficha Contrato Venta",
            RecRef,
            true);

        Hyperlink(Url);
    end;

    var
        ProyectoEmpresaOrigen: Code[20];
}
