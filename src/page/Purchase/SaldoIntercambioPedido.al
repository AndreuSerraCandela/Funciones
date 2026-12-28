page 50096 "Saldo Intercambio Pedido"
{
    Caption = 'Saldo intercambio';
    PageType = CardPart;
    SourceTable = "Purchase Header";
    Editable = false;

    layout
    {
        area(Content)
        {
            field(SaldoIntercambio; SaldoIntercambio)
            {
                ApplicationArea = All;
                Caption = 'Saldo intercambio';
                ToolTip = 'Saldo del intercambio del proveedor, el mismo que muestra el resumen. Si el proveedor no tiene intercambio, el saldo es 0.';
                AutoFormatType = 1;
            }
        }
    }

    trigger OnAfterGetRecord()
    begin
        SaldoIntercambio := CalcularSaldoIntercambio(Rec."Buy-from Vendor No.");
    end;

    trigger OnAfterGetCurrRecord()
    begin
        SaldoIntercambio := CalcularSaldoIntercambio(Rec."Buy-from Vendor No.");
    end;

    var
        SaldoIntercambio: Decimal;

    local procedure CalcularSaldoIntercambio(VendorNo: Code[20]): Decimal
    var
        IntercambioEmpresa: Record "Intercambio x Empresa";
        Codigos: List of [Code[20]];
        Codigo: Code[20];
        Total: Decimal;
        SaldoIntercambioRec: Record "Intercambio x Empresa";
    begin
        if VendorNo = '' then
            exit(0);

        IntercambioEmpresa.SetRange(Empresa, CompanyName());
        IntercambioEmpresa.SetRange(Proveedor, VendorNo);
        if IntercambioEmpresa.FindSet() then
            repeat
                if not Codigos.Contains(IntercambioEmpresa."Código Intercambio") then
                    Codigos.Add(IntercambioEmpresa."Código Intercambio");
            until IntercambioEmpresa.Next() = 0;

        foreach Codigo in Codigos do begin
            SaldoIntercambioRec.SetRange("Código Intercambio", Codigo);
            SaldoIntercambioRec.CalcSums(Saldo);
            Total += SaldoIntercambioRec.Saldo;
        end;

        exit(Total);
    end;
}
