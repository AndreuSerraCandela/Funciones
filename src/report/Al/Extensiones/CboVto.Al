reportextension 90100 "Cbo Vto" extends "Customer - Due Payments"
{
    dataset
    {
        modify("Cust. Ledger Entry")
        {
            RequestFilterFields = "Customer No.", "Document Type",
                "Due Date", "Payment Method Code";

        }
    }
}