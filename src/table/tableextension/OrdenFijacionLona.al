tableextension 80006 "Orden fijacion lona" extends "Orden fijación"
{
    fields
    {
        field(50020; "Orden lona origen"; Integer)
        {
            Caption = 'Orden lona origen';
            DataClassification = CustomerContent;
            TableRelation = "Cab Orden fijación"."Nº Orden";

            trigger OnValidate()
            begin
                ComprobarLonaOrigen();
            end;
        }
        field(50021; "Reserva lona origen"; Integer)
        {
            Caption = 'Reserva lona origen';
            DataClassification = CustomerContent;
            TableRelation = "Orden fijación"."Nº Reserva" where("Nº Orden" = field("Orden lona origen"));

            trigger OnValidate()
            begin
                ComprobarLonaOrigen();
            end;
        }
    }

    procedure HayEnlaces(NOrden: Integer): Boolean
    var
        Linea: Record "Orden fijación";
    begin
        if NOrden = 0 then
            exit(false);
        Linea.SetRange("Nº Orden", NOrden);
        Linea.SetFilter("Orden lona origen", '<>%1', 0);
        Linea.SetFilter("Reserva lona origen", '<>%1', 0);
        if not Linea.IsEmpty() then
            exit(true);

        Linea.Reset();
        Linea.SetRange("Orden lona origen", NOrden);
        Linea.SetFilter("Reserva lona origen", '<>%1', 0);
        exit(not Linea.IsEmpty());
    end;

    procedure CargarPlan(NOrden: Integer; var Pasos: List of [Text])
    var
        Linea: Record "Orden fijación";
        Cola: Record "Orden fijación";
        Colas: List of [Text];
        ClaveCola: Text;
        Indice: Integer;
    begin
        Clear(Pasos);
        if not HayEnlaces(NOrden) then
            exit;

        Linea.SetRange("Nº Orden", NOrden);
        if Linea.FindSet() then
            repeat
                if EnCadena(Linea) then begin
                    ColaEnCadena(Linea, Cola);
                    ClaveCola := Clave(Cola);
                    if not Colas.Contains(ClaveCola) then begin
                        Colas.Add(ClaveCola);
                        AñadirPasos(Cola, Pasos);
                    end;
                end;
            until Linea.Next() = 0;

        Linea.Reset();
        Linea.SetRange("Orden lona origen", NOrden);
        Linea.SetFilter("Reserva lona origen", '<>%1', 0);
        if Linea.FindSet() then
            repeat
                ColaEnCadena(Linea, Cola);
                ClaveCola := Clave(Cola);
                if not Colas.Contains(ClaveCola) then begin
                    Colas.Add(ClaveCola);
                    AñadirPasos(Cola, Pasos);
                end;
            until Linea.Next() = 0;

        for Indice := 1 to Pasos.Count() do
            Pasos.Set(Indice, Format(Indice) + '. ' + Pasos.Get(Indice));
    end;

    procedure OrdenarLineas(var Origen: Record "Orden fijación"; var Reservas: List of [Integer])
    var
        Linea: Record "Orden fijación";
        Cola: Record "Orden fijación";
        Cadena: List of [Integer];
        ColasEmitidas: List of [Text];
        Reserva: Integer;
    begin
        Clear(Reservas);
        Linea.CopyFilters(Origen);
        if not Linea.FindSet() then
            exit;
        repeat
            if not Reservas.Contains(Linea."Nº Reserva") then
                if EnCadena(Linea) then begin
                    ColaEnCadena(Linea, Cola);
                    if not ColasEmitidas.Contains(Clave(Cola)) then begin
                        ColasEmitidas.Add(Clave(Cola));
                        Clear(Cadena);
                        ReservasDeCadena(Cola, Linea."Nº Orden", Cadena);
                        foreach Reserva in Cadena do
                            if not Reservas.Contains(Reserva) then
                                Reservas.Add(Reserva);
                    end;
                end else
                    Reservas.Add(Linea."Nº Reserva");
        until Linea.Next() = 0;
    end;

    local procedure ComprobarLonaOrigen()
    var
        Origen: Record "Orden fijación";
        Destino: Record "Orden fijación";
        Cursor: Record "Orden fijación";
        Pasos: Integer;
    begin
        if (Rec."Orden lona origen" = 0) or (Rec."Reserva lona origen" = 0) then
            exit;
        if (Rec."Orden lona origen" = Rec."Nº Orden") and (Rec."Reserva lona origen" = Rec."Nº Reserva") then
            Error('La lona no puede proceder de la misma línea.');
        if not Origen.Get(Rec."Orden lona origen", Rec."Reserva lona origen") then
            Error('No existe la línea %1 de la orden %2 en esta empresa.', Rec."Reserva lona origen", Rec."Orden lona origen");

        Destino.SetRange("Orden lona origen", Rec."Orden lona origen");
        Destino.SetRange("Reserva lona origen", Rec."Reserva lona origen");
        if Destino.FindSet() then
            repeat
                if (Destino."Nº Orden" <> Rec."Nº Orden") or (Destino."Nº Reserva" <> Rec."Nº Reserva") then
                    Error(
                        'La lona de la orden %1, reserva %2, ya se coloca en la orden %3, reserva %4.',
                        Rec."Orden lona origen", Rec."Reserva lona origen", Destino."Nº Orden", Destino."Nº Reserva");
            until Destino.Next() = 0;

        Cursor := Origen;
        for Pasos := 1 to 50 do begin
            if (Cursor."Nº Orden" = Rec."Nº Orden") and (Cursor."Nº Reserva" = Rec."Nº Reserva") then
                Error('La cadena de lonas vuelve sobre la misma línea.');
            if (Cursor."Orden lona origen" = 0) or (Cursor."Reserva lona origen" = 0) then
                exit;
            if not Origen.Get(Cursor."Orden lona origen", Cursor."Reserva lona origen") then
                exit;
            Cursor := Origen;
        end;
        Error('La cadena de lonas es demasiado larga o vuelve sobre sí misma.');
    end;

    local procedure EnCadena(Linea: Record "Orden fijación"): Boolean
    var
        Destino: Record "Orden fijación";
    begin
        if (Linea."Orden lona origen" <> 0) and (Linea."Reserva lona origen" <> 0) then
            exit(true);
        Destino.SetRange("Orden lona origen", Linea."Nº Orden");
        Destino.SetRange("Reserva lona origen", Linea."Nº Reserva");
        exit(not Destino.IsEmpty());
    end;

    local procedure ColaEnCadena(Linea: Record "Orden fijación"; var Cola: Record "Orden fijación")
    var
        Destino: Record "Orden fijación";
        Pasos: Integer;
    begin
        Cola := Linea;
        for Pasos := 1 to 50 do begin
            Destino.SetRange("Orden lona origen", Cola."Nº Orden");
            Destino.SetRange("Reserva lona origen", Cola."Nº Reserva");
            if not Destino.FindFirst() then
                exit;
            Cola := Destino;
        end;
    end;

    local procedure AñadirPasos(Cola: Record "Orden fijación"; var Pasos: List of [Text])
    var
        Actual: Record "Orden fijación";
        Origen: Record "Orden fijación";
        PasosCadena: Integer;
        EsCola: Boolean;
    begin
        Actual := Cola;
        EsCola := true;
        for PasosCadena := 1 to 50 do begin
            if (Actual."Orden lona origen" = 0) or (Actual."Reserva lona origen" = 0) then begin
                Pasos.Add('Colocar la lona nueva en ' + Describir(Actual) + '.');
                exit;
            end;
            if not Origen.Get(Actual."Orden lona origen", Actual."Reserva lona origen") then begin
                Pasos.Add('Aviso: la orden ' + Format(Actual."Nº Orden") + ', reserva ' + Format(Actual."Nº Reserva") + ', apunta a una línea que no existe.');
                exit;
            end;
            if EsCola and (Actual."Guardar o Tirar" <> Actual."Guardar o Tirar"::" ") then
                Pasos.Add('Retirar la lona de ' + Describir(Actual) + ' y ' + LowerCase(Format(Actual."Guardar o Tirar")) + '.');
            Pasos.Add('Pasar la lona de ' + Describir(Origen) + ' a ' + Describir(Actual) + '.');
            EsCola := false;
            Actual := Origen;
        end;
        Pasos.Add('Aviso: la cadena de lonas es demasiado larga o vuelve sobre sí misma.');
    end;

    local procedure ReservasDeCadena(Cola: Record "Orden fijación"; NOrden: Integer; var Reservas: List of [Integer])
    var
        Actual: Record "Orden fijación";
        Origen: Record "Orden fijación";
        PasosCadena: Integer;
    begin
        Actual := Cola;
        for PasosCadena := 1 to 50 do begin
            if Actual."Nº Orden" = NOrden then
                Reservas.Add(Actual."Nº Reserva");
            if (Actual."Orden lona origen" = 0) or (Actual."Reserva lona origen" = 0) then
                exit;
            if not Origen.Get(Actual."Orden lona origen", Actual."Reserva lona origen") then
                exit;
            Actual := Origen;
        end;
    end;

    local procedure Describir(Linea: Record "Orden fijación"): Text
    var
        Recurso: Record Resource;
        Texto: Text;
    begin
        if Linea.Empresa <> '' then
            Recurso.ChangeCompany(Linea.Empresa);
        if Recurso.Get(Linea."Nº Recurso") then
            Texto := Recurso."No." + ' ' + Recurso.Name
        else
            Texto := Linea."Nº Recurso";
        Texto += ' (orden ' + Format(Linea."Nº Orden") + ')';
        exit(Texto);
    end;

    local procedure Clave(Linea: Record "Orden fijación"): Text
    begin
        exit(Format(Linea."Nº Orden") + '|' + Format(Linea."Nº Reserva"));
    end;
}
