/// <summary>
/// PageExtension Texto Presupuesto ext (ID 80014).
/// Recupera textos ampliados perdidos desde las líneas de comentario del pedido contrato.
/// </summary>
pageextension 80014 "Texto Presupuesto ext" extends "Texto Presupuesto"
{
    actions
    {
        addlast(processing)
        {
            action(RecuperarDesdeContrato)
            {
                ApplicationArea = All;
                Caption = 'Recuperar desde contrato';
                Image = Restore;
                ToolTip = 'Vuelve a crear las líneas de texto ampliado a partir de los comentarios (líneas en blanco) del pedido de contrato del proyecto, debajo del recurso.';

                trigger OnAction()
                var
                    Contexto: Record "Texto Presupuesto";
                    GestionProyecto: Codeunit "Gestion Proyecto";
                begin
                    Contexto.CopyFilters(Rec);
                    GestionProyecto.RecuperarTextoPresupuestoDesdeContrato(Contexto);
                    CurrPage.Update(false);
                end;
            }
        }
        addlast(Promoted)
        {
            actionref(RecuperarDesdeContrato_Promoted; RecuperarDesdeContrato)
            {
            }
        }
    }
}