/// <summary>
/// Edita una copia de la imagen del recurso y solo la guarda en la línea de la orden.
/// </summary>
page 50093 "Editor imagen recurso orden"
{
    PageType = Card;
    SourceTable = "Orden fijación";
    ApplicationArea = All;
    UsageCategory = None;
    Caption = 'Editar imagen del recurso';

    layout
    {
        area(Content)
        {
            usercontrol(Editor; "Editor Foto Fijacion")
            {
                ApplicationArea = All;

                trigger ControlReady()
                begin
                    CargarImagen();
                end;

                trigger ImagenGuardada(Base64: Text)
                begin
                    GuardarImagen(Base64);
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
            action(GuardarImagenEditada)
            {
                ApplicationArea = All;
                Caption = 'Guardar imagen';
                Image = Save;
                Promoted = true;
                PromotedCategory = Process;
                PromotedIsBig = true;
                ToolTip = 'Guarda la imagen editada únicamente en la línea de la orden de fijación.';

                trigger OnAction()
                begin
                    CurrPage.Editor.Guardar();
                end;
            }
        }
    }

    var
        SinDatosErr: Label 'No hay datos de la imagen para guardar.';
        NoCargaErr: Label 'No se pudo cargar la imagen del recurso %1.';

    local procedure CargarImagen()
    var
        Resource: Record Resource;
        TipoRecurso: Record "Tipo recurso";
        TempBlob: Codeunit "Temp Blob";
        Base64Convert: Codeunit "Base64 Convert";
        Control: Codeunit ControlProcesos;
        ImageOutStream: OutStream;
        ImageInStream: InStream;
        Base64: Text;
        RutaImagen: Text;
    begin
        if Rec.Image.HasValue() then begin
            TempBlob.CreateOutStream(ImageOutStream);
            Rec.Image.ExportStream(ImageOutStream);
            TempBlob.CreateInStream(ImageInStream);
            Base64 := Base64Convert.ToBase64(ImageInStream);
            CurrPage.Editor.CargarImagen(Base64, 'jpg');
            exit;
        end;

        if Rec."Empresa" <> '' then begin
            Resource.ChangeCompany(Rec."Empresa");
            TipoRecurso.ChangeCompany(Rec."Empresa");
        end;

        if not Resource.Get(Rec."Nº Recurso") then
            Error(NoCargaErr, Rec."Nº Recurso");
        if not TipoRecurso.Get(Resource."Tipo recurso") then
            Error(NoCargaErr, Rec."Nº Recurso");

        RutaImagen := CopyStr(TipoRecurso."Ruta imagenes", 6) + '\' + Resource."No." + '.jpg';
        Base64 := Control.GetFileAsBase64(RutaImagen, 'http://192.168.10.226:8089');
        if Base64 = '' then
            Error(NoCargaErr, Rec."Nº Recurso");

        CurrPage.Editor.CargarImagen(Base64, 'jpg');
    end;

    local procedure GuardarImagen(Base64: Text)
    var
        TempBlob: Codeunit "Temp Blob";
        Base64Convert: Codeunit "Base64 Convert";
        ImageOutStream: OutStream;
        ImageInStream: InStream;
    begin
        if Base64 = '' then
            Error(SinDatosErr);

        TempBlob.CreateOutStream(ImageOutStream);
        Base64Convert.FromBase64(Base64, ImageOutStream);
        TempBlob.CreateInStream(ImageInStream);
        Rec.Image.ImportStream(ImageInStream, Rec."Nº Recurso" + '.jpg');
        Rec.Modify(true);

        CurrPage.Close();
    end;
}
