/// <summary>
/// Page Proyectos Interempresa (ID 50086).
/// Lista temporal con los proyectos relacionados en otras empresas del grupo.
/// </summary>
page 50086 "Proyectos Interempresa"
{
    Caption = 'Proyectos en otras empresas';
    PageType = List;
    SourceTable = Job;
    SourceTableTemporary = true;
    Editable = false;
    UsageCategory = None;
    ApplicationArea = All;

    layout
    {
        area(content)
        {
            repeater(Proyectos)
            {
                field("Empresa Origen"; Rec."Empresa Origen")
                {
                    ApplicationArea = All;
                    Caption = 'Empresa';
                    ToolTip = 'Empresa del grupo en la que está el proyecto.';

                    trigger OnDrillDown()
                    begin
                        AbrirProyectoEmpresa();
                    end;
                }
                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                    Caption = 'Nº proyecto';
                    ToolTip = 'Número del proyecto en la otra empresa.';

                    trigger OnDrillDown()
                    begin
                        AbrirProyectoEmpresa();
                    end;
                }
                field("Proyecto en empresa Origen"; Rec."Proyecto en empresa Origen")
                {
                    ApplicationArea = All;
                    ToolTip = 'Proyecto correspondiente en la empresa origen. Pulse para abrirlo.';

                    trigger OnDrillDown()
                    begin
                        AbrirProyectoEnEmpresaOrigen();
                    end;
                }
                field(Description; Rec.Description)
                {
                    ApplicationArea = All;
                    ToolTip = 'Descripción del proyecto.';

                    trigger OnDrillDown()
                    begin
                        AbrirProyectoEmpresa();
                    end;
                }
                field("Bill-to Name"; Rec."Bill-to Name")
                {
                    ApplicationArea = All;
                    ToolTip = 'Cliente al que se factura el proyecto.';
                }
                field("Starting Date"; Rec."Starting Date")
                {
                    ApplicationArea = All;
                    ToolTip = 'Fecha inicial del proyecto.';
                }
                field("Ending Date"; Rec."Ending Date")
                {
                    ApplicationArea = All;
                    ToolTip = 'Fecha final del proyecto.';
                }
                field(Status; Rec.Status)
                {
                    ApplicationArea = All;
                    ToolTip = 'Estado del proyecto.';
                }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(AbrirProyecto)
            {
                ApplicationArea = All;
                Caption = 'Abrir proyecto';
                Image = Job;
                Scope = Repeater;
                ToolTip = 'Abre la ficha del proyecto en la empresa correspondiente.';

                trigger OnAction()
                begin
                    AbrirProyectoEmpresa();
                end;
            }
        }
        area(Promoted)
        {
            group(Category_Process)
            {
                actionref(AbrirProyecto_Promoted; AbrirProyecto) { }
            }
        }
    }

    /// <summary>
    /// Carga en la página los proyectos localizados previamente.
    /// </summary>
    /// <param name="TempProyectoInter">Temporal con los proyectos a mostrar.</param>
    procedure CargarProyectos(var TempProyectoInter: Record Job temporary)
    begin
        Rec.Reset();
        Rec.DeleteAll();
        if TempProyectoInter.FindSet() then
            repeat
                Rec := TempProyectoInter;
                if Rec.Insert() then;
            until TempProyectoInter.Next() = 0;
        if Rec.FindFirst() then;
    end;

    local procedure AbrirProyectoEmpresa()
    var
        JobDestino: Record Job;
        RecRef: RecordRef;
        Url: Text;
    begin
        if Rec."Empresa Origen" = '' then
            exit;

        JobDestino.ChangeCompany(Rec."Empresa Origen");
        if not JobDestino.Get(Rec."No.") then
            Error(
                'No se encuentra el proyecto %1 en la empresa %2.',
                Rec."No.", Rec."Empresa Origen");

        JobDestino.SetRecFilter();
        RecRef.GetTable(JobDestino);

        Url := GetUrl(
            ClientType::Current,
            Rec."Empresa Origen",
            ObjectType::Page,
            Page::"Job Card",
            RecRef,
            true);

        Hyperlink(Url);
    end;

    local procedure AbrirProyectoEnEmpresaOrigen()
    var
        JobEnEmpresa: Record Job;
        JobOrigen: Record Job;
        RecRef: RecordRef;
        EmpresaOrigen: Text[30];
        Url: Text;
    begin
        if Rec."Proyecto en empresa Origen" = '' then
            exit;
        if Rec."Empresa Origen" = '' then
            exit;

        JobEnEmpresa.ChangeCompany(Rec."Empresa Origen");
        if not JobEnEmpresa.Get(Rec."No.") then
            Error(
                'No se encuentra el proyecto %1 en la empresa %2.',
                Rec."No.", Rec."Empresa Origen");

        EmpresaOrigen := JobEnEmpresa."Empresa Origen";
        if EmpresaOrigen = '' then
            exit;

        JobOrigen.ChangeCompany(EmpresaOrigen);
        if not JobOrigen.Get(Rec."Proyecto en empresa Origen") then
            Error(
                'No se encuentra el proyecto %1 en la empresa %2.',
                Rec."Proyecto en empresa Origen", EmpresaOrigen);

        JobOrigen.SetRecFilter();
        RecRef.GetTable(JobOrigen);

        Url := GetUrl(
            ClientType::Current,
            EmpresaOrigen,
            ObjectType::Page,
            Page::"Job Card",
            RecRef,
            true);

        Hyperlink(Url);
    end;
}
