report 50062 "Plan trabajo fijación"
{
    Caption = 'Plan de trabajo de fijación';
    ApplicationArea = All;
    DefaultLayout = RDLC;
    RDLCLayout = './src/report/layout/PlanTrabajoFijacion.rdlc';

    dataset
    {
        dataitem(Cabecera; "Cab Orden fijación")
        {
            RequestFilterFields = "Nº Orden";
            column(OrdenNo; "Nº Orden") { }
            column(FechaTxt; Format("Fecha fijación")) { }

            dataitem(Paso; Integer)
            {
                DataItemTableView = sorting(Number);
                column(Texto; TextoPaso) { }

                trigger OnPreDataItem()
                begin
                    Paso.SetRange(Number, 1, Pasos.Count());
                end;

                trigger OnAfterGetRecord()
                begin
                    TextoPaso := Pasos.Get(Paso.Number);
                end;
            }

            trigger OnAfterGetRecord()
            var
                Linea: Record "Orden fijación";
            begin
                Clear(Pasos);
                if not Linea.HayEnlaces(Cabecera."Nº Orden") then
                    CurrReport.Skip();
                Linea.CargarPlan(Cabecera."Nº Orden", Pasos);
                if Pasos.Count() = 0 then
                    CurrReport.Skip();
            end;
        }
    }

    var
        Pasos: List of [Text];
        TextoPaso: Text;
}
