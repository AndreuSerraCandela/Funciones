/// <summary>
/// PageExtension PostedPurchaseCr (ID 80217) extends Posted Purchase Credit Memo.
/// </summary>
pageextension 80217 PostedPurchaseCr extends "Posted Purchase Credit Memo"
{
    actions
    {
        addlast("&Cr. Memo")
        {
            action("Reenviar SII")
            {
                ApplicationArea = All;
                Image = SendElectronicDocument;
                trigger OnAction()
                Var
                    GestiónSII: Report "Gestión SII";
                    SalesInv: Record "Purch. Cr. Memo Hdr.";
                    DocType: Option " ",Payment,Invoice,"Credit Memo","Finance Charge Memo",Reminder,Refund,,,,,,,,,,,,,,,Bill;
                    r114: Record "Purch. Inv. Header";
                BEGIN

                    //-SII1
                    CurrPage.SETSELECTIONFILTER(SalesInv);
                    if SalesInv.FINDFIRST THEN
                        REPEAT
                            r114.INIT;
                            GestiónSII.CreateOrUpdateFilePurch(r114, SalesInv, TRUE);
                        //GestiónSII.SetRegeneracion(2,SalesInv."No.",DocType::Invoice,SalesInv."Posting Date",SalesInv."Currency Code",TRUE);
                        //GestiónSII.USEREQUESTFORM:=FALSE;
                        //GestiónSII.RUN;
                        UNTIL SalesInv.NEXT = 0;
                    //+SII1
                END;
            }
            action("Reenviar Modificacion SII")
            {
                ApplicationArea = All;
                Image = SendElectronicDocument;
                Caption = 'Reenviar Modificacion SII';
                trigger OnAction()
                Var
                    GestiónSII: Report "Gestión SII";
                    SalesInv: Record "Purch. Cr. Memo Hdr.";
                    r114: Record "Purch. Inv. Header";
                    DocType: Option " ",Payment,Invoice,"Credit Memo","Finance Charge Memo",Reminder,Refund,,,,,,,,,,,,,,,Bill;
                BEGIN

                    //-SII1
                    CurrPage.SETSELECTIONFILTER(SalesInv);
                    CurrPage.SETSELECTIONFILTER(SalesInv);
                    if SalesInv.FINDFIRST THEN
                        REPEAT
                            r114.INIT;
                            GestiónSII.CreateOrUpdateFilePurchA1(r114, SalesInv, TRUE);
                        UNTIL SalesInv.NEXT = 0;
                    //+SII1
                END;
            }
            action("Actualiza Situacion SII")
            {
                ApplicationArea = All;
                Image = Refresh;
                Caption = 'Actualiza Situacion SII';
                trigger OnAction()
                Var
                    rGes: Codeunit "Gestion Proyecto";
                BEGIN
                    CLEAR(rGes);
                    rGes.SiiMensajes;
                END;
            }

        }

    }
}
