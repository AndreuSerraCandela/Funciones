page 50097 "Lineas Pedido Compra Articulos"
{
    ApplicationArea = All;
    Caption = 'Líneas pedidos de compra (artículos)';
    PageType = List;
    SourceTable = "Purchase Line";
    UsageCategory = Lists;
    Editable = false;
    InsertAllowed = false;
    DeleteAllowed = false;
    ModifyAllowed = false;
    SourceTableView = where("Document Type" = const(Order), Type = const(Item));

    layout
    {
        area(Content)
        {
            repeater(General)
            {
                field("Document No."; Rec."Document No.")
                {
                    ApplicationArea = All;
                    ToolTip = 'Número del pedido de compra.';

                    trigger OnDrillDown()
                    begin
                        AbrirPedido();
                    end;
                }
                field("Buy-from Vendor No."; Rec."Buy-from Vendor No.")
                {
                    ApplicationArea = All;
                    ToolTip = 'Proveedor del pedido.';
                }
                field("No."; Rec."No.")
                {
                    ApplicationArea = All;
                    ToolTip = 'Número de artículo.';
                }
                field(Description; Rec.Description)
                {
                    ApplicationArea = All;
                    ToolTip = 'Descripción de la línea.';
                }
                field(Quantity; Rec.Quantity)
                {
                    ApplicationArea = All;
                    ToolTip = 'Cantidad pedida.';
                }
                field("Outstanding Quantity"; Rec."Outstanding Quantity")
                {
                    ApplicationArea = All;
                    ToolTip = 'Cantidad pendiente de recibir.';
                }
                field("Direct Unit Cost"; Rec."Direct Unit Cost")
                {
                    ApplicationArea = All;
                    ToolTip = 'Coste unitario.';
                }
                field("Expected Receipt Date"; Rec."Expected Receipt Date")
                {
                    ApplicationArea = All;
                    ToolTip = 'Fecha prevista de recepción.';
                }
                field("Location Code"; Rec."Location Code")
                {
                    ApplicationArea = All;
                    ToolTip = 'Almacén.';
                }
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(AbrirPedidoCompra)
            {
                ApplicationArea = All;
                Caption = 'Abrir pedido';
                Image = Document;
                ToolTip = 'Abre el pedido de compra de la línea seleccionada.';

                trigger OnAction()
                begin
                    AbrirPedido();
                end;
            }
        }
        area(Promoted)
        {
            actionref(AbrirPedido_Promoted; AbrirPedidoCompra) { }
        }
    }

    local procedure AbrirPedido()
    var
        PurchaseHeader: Record "Purchase Header";
    begin
        if PurchaseHeader.Get(Rec."Document Type", Rec."Document No.") then
            Page.Run(Page::"Purchase Order", PurchaseHeader);
    end;
}
