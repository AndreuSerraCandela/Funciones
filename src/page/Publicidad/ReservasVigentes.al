/// <summary>
/// Page Reservas en Vigor (ID 50094).
/// Lista las reservas cuya fecha final es hoy o posterior (sin límite por el futuro, porque los
/// proyectos se adelantan) para elegir recursos al asignar producción y en las órdenes de fijación.
/// Por defecto se filtra por cliente, pero el filtro se puede quitar con "Todos los clientes".
/// </summary>
page 50094 "Reservas en Vigor"
{
    Caption = 'Reservas en vigor';
    PageType = List;
    SourceTable = Reserva;
    SourceTableView = sorting("Nº Proyecto", "Fecha inicio");
    InsertAllowed = false;
    ModifyAllowed = false;
    DeleteAllowed = false;

    layout
    {
        area(Content)
        {
            group(Filtros)
            {
                Caption = 'Filtros';
                field(TodosClientes; TodosClientes)
                {
                    ApplicationArea = All;
                    Caption = 'Todos los clientes';
                    ToolTip = 'Quita el filtro por cliente y muestra las reservas en vigor de todos los clientes.';

                    trigger OnValidate()
                    begin
                        AplicarFiltros();
                        CurrPage.Update(false);
                    end;
                }
                field(ClienteFiltro; ClienteFiltro)
                {
                    ApplicationArea = All;
                    Caption = 'Cliente';
                    ToolTip = 'Cliente de las reservas que se muestran. Por defecto es el cliente del proyecto desde el que se asigna.';
                    Editable = not TodosClientes;

                    trigger OnValidate()
                    begin
                        AplicarFiltros();
                        CurrPage.Update(false);
                    end;
                }
            }
            repeater(Reservas)
            {
                Editable = false;
                field("Nº Reserva"; Rec."Nº Reserva") { ApplicationArea = All; }
                field("Fecha inicio"; Rec."Fecha inicio") { ApplicationArea = All; }
                field("Fecha fin"; Rec."Fecha fin") { ApplicationArea = All; }
                field("Nº Recurso"; Rec."Nº Recurso") { ApplicationArea = All; }
                field(Descripcion; Rec.Descripción)
                {
                    ApplicationArea = All;
                    Caption = 'Descripción';
                }
                field(Estado; Rec.Estado) { ApplicationArea = All; }
                field("Cód. Cliente"; Rec."Cód. Cliente") { ApplicationArea = All; }
                field("Nº Proyecto"; Rec."Nº Proyecto") { ApplicationArea = All; }
                field(NombreProyecto; NombreProyecto)
                {
                    ApplicationArea = All;
                    Caption = 'Descripción proyecto';
                }
                field("Nº linea proyecto"; Rec."Nº linea proyecto") { ApplicationArea = All; }
                field("Tipo (presupuesto)"; Rec."Tipo (presupuesto)") { ApplicationArea = All; }
                field("Nº (presupuesto)"; Rec."Nº (presupuesto)") { ApplicationArea = All; }
                field(Zona; Rec.Zona) { ApplicationArea = All; }
                field(Municipo; Rec.Municipo) { ApplicationArea = All; }
            }
        }
    }

    var
        Job: Record Job;
        Empresa: Text[30];
        ClienteFiltro: Code[20];
        TodosClientes: Boolean;
        NombreProyecto: Text[100];

    trigger OnOpenPage()
    begin
        if Empresa <> '' then
            Job.ChangeCompany(Empresa);
        AplicarFiltros();
    end;

    trigger OnAfterGetRecord()
    begin
        if not Job.Get(Rec."Nº Proyecto") then
            Job.Init();
        NombreProyecto := Job.Description;
    end;

    /// <summary>
    /// Configurar. Debe llamarse antes de abrir la página.
    /// </summary>
    /// <param name="pEmpresa">Empresa de las reservas. Vacío para la empresa actual.</param>
    /// <param name="pCliente">Cliente por el que se filtra inicialmente. Vacío para ver todos.</param>
    procedure Configurar(pEmpresa: Text[30]; pCliente: Code[20])
    begin
        Empresa := pEmpresa;
        ClienteFiltro := pCliente;
        TodosClientes := pCliente = '';
        if Empresa <> '' then
            Rec.ChangeCompany(Empresa);
    end;

    /// <summary>
    /// DevuelveSeleccion. Devuelve en Reserva las filas seleccionadas en la lista.
    /// </summary>
    /// <param name="Reserva">VAR Record Reserva.</param>
    procedure DevuelveSeleccion(var Reserva: Record Reserva)
    begin
        if Empresa <> '' then
            Reserva.ChangeCompany(Empresa);
        CurrPage.SetSelectionFilter(Reserva);
    end;

    local procedure AplicarFiltros()
    begin
        // Solo filtro "por abajo": los proyectos se adelantan, así que no se limita por el futuro.
        Rec.SetFilter("Fecha fin", '>=%1', Today);
        Rec.SetFilter(Estado, '<>%1&<>%2', Rec.Estado::Libre, Rec.Estado::Anulado);
        if TodosClientes or (ClienteFiltro = '') then
            Rec.SetRange("Cód. Cliente")
        else
            Rec.SetRange("Cód. Cliente", ClienteFiltro);
    end;
}
