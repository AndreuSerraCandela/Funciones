/// <summary>
/// PageExtension Sales Line FactBox Funciones (ID 80004).
/// Añade el contador de contratos relacionados en otras empresas del grupo.
/// </summary>
pageextension 80004 "SalesLineFactBoxFunciones" extends "Sales Line FactBox"
{
    layout
    {
        addlast(content)
        {
            field(ContratosInterempresa; NoContratosInterempresa)
            {
                ApplicationArea = All;
                Caption = 'Interempresa';
                BlankZero = true;
                ToolTip = 'Especifica el número de contratos relacionados en otras empresas del grupo, localizados a través de los recursos del proyecto del contrato.';

                trigger OnDrillDown()
                var
                    Contrato: Record "Sales Header";
                    TempContratoInter: Record "Sales Header" temporary;
                    GestionProyecto: Codeunit "Gestion Proyecto";
                    ContratosInterempresaPage: Page "Contratos Interempresa";
                begin
                    if not Contrato.Get(Rec."Document Type", Rec."Document No.") then
                        exit;

                    if GestionProyecto.ObtenerContratosInterempresa(Contrato, TempContratoInter) = 0 then
                        exit;

                    ContratosInterempresaPage.CargarContratos(TempContratoInter);
                    ContratosInterempresaPage.RunModal();
                end;
            }
        }
    }

    trigger OnAfterGetRecord()
    var
        Contrato: Record "Sales Header";
        TempContratoInter: Record "Sales Header" temporary;
        GestionProyecto: Codeunit "Gestion Proyecto";
    begin
        NoContratosInterempresa := 0;
        if Contrato.Get(Rec."Document Type", Rec."Document No.") then
            NoContratosInterempresa := GestionProyecto.ObtenerContratosInterempresa(Contrato, TempContratoInter);
    end;

    var
        NoContratosInterempresa: Integer;
}
