/// <summary>
/// PageExtension PostedPurcReceiptLines (ID 80218) extends Posted Purchase Receipt Lines.
/// </summary>
pageextension 80218 PostedPurcReceiptLines extends "Posted Purchase Receipt Lines"
{
    layout
    {
        addafter("Buy-from Vendor No.")
        {
            field(Nombre; Name())
            {
                ApplicationArea = all;
            }
        }
    }
    /// <summary>
    /// Name.
    /// </summary>
    /// <returns>Return value of type Text.</returns>
    procedure Name(): Text
    var
        Vendor: Record Vendor;
    begin
        if Vendor.Get(Rec."Buy-from Vendor No.") Then exit(Vendor.Name);
    end;
}
