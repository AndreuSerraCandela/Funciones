/// <summary>
/// Editor de fotos de órdenes de fijación. Sustituye la foto original por la editada.
/// </summary>
page 50091 "Editor foto fijacion"
{
    PageType = Card;
    SourceTable = "Imagenes Orden fijación";
    ApplicationArea = All;
    UsageCategory = None;
    Caption = 'Editar foto de fijación';

    layout
    {
        area(Content)
        {
            usercontrol(Editor; "Editor Foto Fijacion")
            {
                ApplicationArea = All;

                trigger ControlReady()
                begin
                    CargarFoto();
                end;

                trigger ImagenGuardada(Base64: Text)
                begin
                    GuardarFoto(Base64);
                end;

                trigger ErrorEditor(Mensaje: Text)
                begin
                    Error(Mensaje);
                end;
            }
        }
    }

    actions
    {
        area(Processing)
        {
            action(GuardarFotoEditada)
            {
                ApplicationArea = All;
                Caption = 'Guardar foto';
                Image = Save;
                Promoted = true;
                PromotedCategory = Process;
                PromotedIsBig = true;
                ToolTip = 'Guarda la foto editada y sustituye la original.';

                trigger OnAction()
                begin
                    CurrPage.Editor.Guardar();
                end;
            }
        }
    }

    var
        SinDatosErr: Label 'No hay datos de la foto para guardar.';
        NoCargaErr: Label 'No se pudo cargar la foto original. Inténtelo de nuevo más tarde.';

    local procedure CargarFoto()
    var
        Control: Codeunit "ControlProcesos";
        Base64: Text;
    begin
        if Rec.Url = '' then begin
            CurrPage.Editor.CargarImagen('', '');
            exit;
        end;

        Base64 := Control.ToBase64StringOcr(Rec.Url);
        if Base64 = '' then
            Error(NoCargaErr);

        CurrPage.Editor.CargarImagen(Base64, LowerCase(Rec.Extension));
    end;

    local procedure GuardarFoto(Base64: Text)
    var
        Control: Codeunit "ControlProcesos";
        NuevaUrl: Text;
        NuevoId: Integer;
    begin
        if Base64 = '' then
            Error(SinDatosErr);

        NuevaUrl := Control.FormBase64ToUrl(Base64, Rec.Nombre + '.jpg', NuevoId);
        Rec.Url := CopyStr(NuevaUrl, 1, MaxStrLen(Rec.Url));
        Rec.Id := NuevoId;
        Rec.Validate(Extension, 'jpg');
        Rec.Modify(true);

        CurrPage.Close();
    end;
}
