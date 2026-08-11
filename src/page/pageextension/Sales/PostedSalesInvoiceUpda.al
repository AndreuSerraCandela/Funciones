/// <summary>
/// PageExtension ModDatosFactura (ID 80108) extends Page 10765.
/// </summary>
pageextension 80108 ModDatosFactura extends "Posted Sales Invoice - Update"
{
    layout
    {
        addafter("Posting Date")
        {
            field("Posting Description"; Rec."Posting Description")
            {
                Caption = 'Texto Factura';
                ApplicationArea = All;

            }
            field("Due Date"; DueDate)
            {
                Caption = 'Fecha Vencimiento';
                ApplicationArea = All;
                Editable = true;
                trigger OnValidate()
                var
                    Control: Codeunit ControlProcesos;
                begin
                    Control.CambiarVto(Rec, DueDate);
                end;

            }
            field("Prepayment Invoice"; Rec."Prepayment Invoice")
            {
                ApplicationArea = All;
            }
        }
    }
    var
        DueDate: Date;

    trigger OnOpenPage()
    begin
        DueDate := Rec."Due Date";
    end;
}
