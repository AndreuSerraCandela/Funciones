/// <summary>
/// Editor de fotos de órdenes de fijación: lápiz, flecha, texto y deshacer.
/// Lógica portada del editor de Dosiers (static/js/app.js).
/// </summary>
controladdin "Editor Foto Fijacion"
{
    Scripts = 'src/controladdin/editorFotoFijacion.js';
    HorizontalStretch = true;
    VerticalStretch = true;
    RequestedHeight = 640;
    MinimumHeight = 400;

    /// <summary>Carga la foto en base64 (vacío = lienzo en blanco).</summary>
    procedure CargarImagen(Base64: Text; Extension: Text);
    /// <summary>Pide al editor la imagen actual; responde con el evento ImagenGuardada.</summary>
    procedure Guardar();

    event ControlReady();
    event ImagenGuardada(Base64: Text);
    event ErrorEditor(Mensaje: Text);
}
