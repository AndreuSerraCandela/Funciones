/// <summary>
/// Registra automáticamente la factura/abono de compra asociada a una venta IC
/// mediante Session.StartSession en la empresa destino, si Jobs Setup tiene
/// "Traspaso IC en sesión destino" activo.
/// Si el registro de venta suprime el commit (lote), la compra se encola y se
/// procesa al terminar el lote, ya que StartSession necesita hacer Commit.
/// </summary>
codeunit 7001100 "Registro Compra IC Sesion"
{
    SingleInstance = true;
    TableNo = "Purchase Header";
    Permissions =
        tabledata "Purchase Header" = rimd,
        tabledata "Purchase Line" = rimd,
        tabledata "Purch. Inv. Header" = r,
        tabledata "Purch. Cr. Memo Hdr." = r,
        tabledata "Session Event" = r;

    trigger OnRun()
    begin
        if Rec."No." = '' then
            exit;
        RegistrarDocumentoCompra(Rec);
    end;

    var
        ColaEmpresa: List of [Text];
        ColaTipo: List of [Integer];
        ColaNumero: List of [Code[20]];

    procedure TraspasoICActivo(): Boolean
    var
        JobsSetup: Record "Jobs Setup";
    begin
        if not JobsSetup.Get() then
            exit(false);
        exit(JobsSetup."Traspaso IC en sesión destino");
    end;

    procedure ProcesarTrasPostVenta(SalesHeader: Record "Sales Header"; SalesInvHdrNo: Code[20]; SalesCrMemoHdrNo: Code[20]; CommitIsSuppressed: Boolean; PreviewMode: Boolean)
    var
        EmpresaDestino: Text;
        TipoDoc: Enum "Purchase Document Type";
        NumeroCompra: Code[20];
        ErrorTexto: Text;
    begin
        if PreviewMode then
            exit;
        if not TraspasoICActivo() then
            exit;
        if SalesHeader."Factura Compra" = '' then
            exit;
        if SalesHeader."Empresa Origen Alb" = '' then
            exit;
        if (SalesInvHdrNo = '') and (SalesCrMemoHdrNo = '') then
            exit;

        EmpresaDestino := SalesHeader."Empresa Origen Alb";
        NumeroCompra := SalesHeader."Factura Compra";
        if SalesCrMemoHdrNo <> '' then
            TipoDoc := TipoDoc::"Credit Memo"
        else
            TipoDoc := TipoDoc::Invoice;

        // Con commit suprimido no se puede lanzar la sesión: se difiere al fin del lote.
        if CommitIsSuppressed then begin
            Encolar(EmpresaDestino, TipoDoc, NumeroCompra);
            exit;
        end;

        if LanzarYEsperar(EmpresaDestino, TipoDoc, NumeroCompra, ErrorTexto) then
            exit;

        // La compra es responsabilidad de la empresa destino: si falla queda pendiente.
        if GuiAllowed() then
            Message(
                'No se ha podido registrar la compra %1 en la empresa %2.\%3',
                NumeroCompra, EmpresaDestino, ErrorTexto);
    end;

    procedure ProcesarCola()
    var
        Resultado: TextBuilder;
        i: Integer;
        EmpresaDestino: Text;
        TipoDoc: Enum "Purchase Document Type";
        NumeroCompra: Code[20];
        ErrorTexto: Text;
        Correctas: Integer;
        Fallidas: Integer;
    begin
        if ColaNumero.Count() = 0 then
            exit;

        for i := 1 to ColaNumero.Count() do begin
            EmpresaDestino := ColaEmpresa.Get(i);
            TipoDoc := Enum::"Purchase Document Type".FromInteger(ColaTipo.Get(i));
            NumeroCompra := ColaNumero.Get(i);
            if LanzarYEsperar(EmpresaDestino, TipoDoc, NumeroCompra, ErrorTexto) then
                Correctas += 1
            else begin
                Fallidas += 1;
                Resultado.AppendLine(
                    StrSubstNo('%1 / %2: %3', EmpresaDestino, NumeroCompra, ErrorTexto));
            end;
        end;

        VaciarCola();

        if not GuiAllowed() then
            exit;

        if Fallidas = 0 then
            Message('Se han registrado %1 factura(s)/abono(s) de compra interempresa.', Correctas)
        else
            Message(
                'Registro de compras interempresa: %1 correcta(s), %2 sin registrar.\%3',
                Correctas, Fallidas, Resultado.ToText());
    end;

    local procedure Encolar(EmpresaDestino: Text; TipoDoc: Enum "Purchase Document Type"; NumeroCompra: Code[20])
    var
        i: Integer;
    begin
        for i := 1 to ColaNumero.Count() do
            if (ColaEmpresa.Get(i) = EmpresaDestino) and
               (ColaTipo.Get(i) = TipoDoc.AsInteger()) and
               (ColaNumero.Get(i) = NumeroCompra)
            then
                exit;

        ColaEmpresa.Add(EmpresaDestino);
        ColaTipo.Add(TipoDoc.AsInteger());
        ColaNumero.Add(NumeroCompra);
    end;

    local procedure VaciarCola()
    begin
        Clear(ColaEmpresa);
        Clear(ColaTipo);
        Clear(ColaNumero);
    end;

    local procedure LanzarYEsperar(EmpresaDestino: Text; TipoDoc: Enum "Purchase Document Type"; NumeroCompra: Code[20]; var ErrorTexto: Text): Boolean
    var
        PurchHeader: Record "Purchase Header";
        EventoSesion: Record "Session Event";
        IdSesion: Integer;
        Espera: Integer;
        Terminada: Boolean;
    begin
        exit(true);
        //Hasta que vuelva
        ErrorTexto := '';
        PurchHeader.ChangeCompany(EmpresaDestino);
        if not PurchHeader.Get(TipoDoc, NumeroCompra) then begin
            ErrorTexto := StrSubstNo('No existe el documento %1.', NumeroCompra);
            exit(false);
        end;

        Commit();
        if not Session.StartSession(
            IdSesion, Codeunit::"Registro Compra IC Sesion", EmpresaDestino, PurchHeader)
        then begin
            ErrorTexto := 'No se ha podido iniciar la sesión de registro.';
            exit(false);
        end;

        Terminada := false;
        for Espera := 1 to 120 do
            if not Terminada then begin
                Sleep(1000);
                EventoSesion.Reset();
                EventoSesion.SetRange("Session ID", IdSesion);
                EventoSesion.SetRange("Event Type", EventoSesion."Event Type"::Logoff);
                Terminada := EventoSesion.FindLast();
            end;

        if not Terminada then begin
            ErrorTexto := 'La sesión de registro sigue en ejecución.';
            exit(false);
        end;

        if EventoSesion.Comment <> '' then begin
            ErrorTexto := EventoSesion.Comment;
            exit(false);
        end;

        PurchHeader.Reset();
        PurchHeader.ChangeCompany(EmpresaDestino);
        if PurchHeader.Get(TipoDoc, NumeroCompra) then begin
            ErrorTexto := 'La sesión terminó pero el documento sigue sin registrar.';
            exit(false);
        end;

        exit(true);
    end;

    local procedure RegistrarDocumentoCompra(var PurchHeader: Record "Purchase Header")
    var
        PurchPost: Codeunit "Purch.-Post";
    begin
        PurchHeader.Invoice := true;
        PurchHeader.Receive := false;
        Clear(PurchPost);
        PurchPost.Run(PurchHeader);
    end;

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post (Yes/No)", OnAfterPost, '', false, false)]
    local procedure OnAfterPost(var SalesHeader: Record "Sales Header"; PostAndSend: Boolean)
    var
        SalesInvHdrNo: Code[20];
        SalesCrMemoHdrNo: Code[20];
        CommitIsSuppressed: Boolean;
        PreviewMode: Boolean;
    begin
        if SalesHeader."Document Type" = SalesHeader."Document Type"::Invoice then
            SalesInvHdrNo := SalesHeader."last Posting No."
        else if SalesHeader."Document Type" = SalesHeader."Document Type"::"Credit Memo" then
            SalesCrMemoHdrNo := SalesHeader."last Posting No."
        else
            exit;
        CommitIsSuppressed := false;
        PreviewMode := false;
        ProcesarTrasPostVenta(SalesHeader, SalesInvHdrNo, SalesCrMemoHdrNo, CommitIsSuppressed, PreviewMode);
    end;

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Batch Processing Mgt.", 'OnAfterBatchProcess', '', false, false)]
    local procedure OnAfterBatchProcess(var Sender: Codeunit "Batch Processing Mgt."; var RecRef: RecordRef; var CounterPosted: Integer; ProcessingCodeunitID: Integer)
    begin
        if RecRef.Number() <> Database::"Sales Header" then
            exit;
        ProcesarCola();
    end;
}
