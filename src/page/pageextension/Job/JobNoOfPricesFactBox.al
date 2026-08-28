/// <summary>
/// PageExtension Job No. of Prices FactBox Funciones (ID 80003).
/// Añade el contador de proyectos relacionados en otras empresas del grupo.
/// </summary>
pageextension 80003 "JobNoOfPricesFactBoxFunciones" extends "Job No. of Prices FactBox"
{
    layout
    {
        addlast(content)
        {
            field(ProyectosInterempresa; NoProyectosInterempresa)
            {
                ApplicationArea = All;
                Caption = 'Interempresa';
                BlankZero = true;
                ToolTip = 'Especifica el número de proyectos relacionados en otras empresas del grupo, localizados a través de los recursos de las líneas del proyecto.';

                trigger OnDrillDown()
                var
                    TempProyectoInter: Record Job temporary;
                    GestionProyecto: Codeunit "Gestion Proyecto";
                    ProyectosInterempresaPage: Page "Proyectos Interempresa";
                begin
                    if GestionProyecto.ObtenerProyectosInterempresa(Rec, TempProyectoInter) = 0 then
                        exit;

                    ProyectosInterempresaPage.CargarProyectos(TempProyectoInter);
                    ProyectosInterempresaPage.RunModal();
                end;
            }
        }
    }

    trigger OnAfterGetRecord()
    var
        TempProyectoInter: Record Job temporary;
        GestionProyecto: Codeunit "Gestion Proyecto";
    begin
        NoProyectosInterempresa := GestionProyecto.ObtenerProyectosInterempresa(Rec, TempProyectoInter);
    end;

    var
        NoProyectosInterempresa: Integer;
}
