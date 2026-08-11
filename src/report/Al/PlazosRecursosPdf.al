/// <summary>
/// Report Plazos Recursos Pdf (ID 50059). Imprime tres columnas de la matriz de plazos de recursos.
/// </summary>
report 50059 "Plazos Recursos Pdf"
{
    Caption = 'Plazos recurso';
    DefaultLayout = RDLC;
    RDLCLayout = './src/report/layout/PlazosRecursosPdf.rdlc';
    UseRequestPage = false;

    dataset
    {
        dataitem(Linea; Integer)
        {
            column(NumRecurso; NumRecurso) { }
            column(NombreRecurso; NombreRecurso) { }
            column(Referencia; Referencia) { }
            column(Campana1; Campana1) { }
            column(Campana2; Campana2) { }
            column(Campana3; Campana3) { }
            column(ColorCol3; ColorNumero) { }
            column(Titulo1; Titulo[1]) { }
            column(Titulo2; Titulo[2]) { }
            column(Titulo3; Titulo[3]) { }
            column(Rango1; Rango[1]) { }
            column(Rango2; Rango[2]) { }
            column(Rango3; Rango[3]) { }
            column(TextoFiltros; TextoFiltros) { }
            column(FechaImpresion; Format(Today, 0, '<Day,2>/<Month,2>/<Year4>')) { }
            column(TituloInforme; TituloInformeLbl) { }
            column(NumCaption; NumCaptionLbl) { }
            column(NombreCaption; NombreCaptionLbl) { }
            column(RefCaption; RefCaptionLbl) { }

            trigger OnPreDataItem()
            begin
                SetRange(Number, 1, NumRecursos.Count());
            end;

            trigger OnAfterGetRecord()
            begin
                NumRecursos.Get(Number, NumRecurso);
                Nombres.Get(Number, NombreRecurso);
                Referencias.Get(Number, Referencia);
                Campanas1.Get(Number, Campana1);
                Campanas2.Get(Number, Campana2);
                Campanas3.Get(Number, Campana3);
                Colores.Get(Number, ColorNumero);
            end;
        }
    }

    var
        NumRecursos: List of [Text];
        Nombres: List of [Text];
        Referencias: List of [Text];
        Campanas1: List of [Text];
        Campanas2: List of [Text];
        Campanas3: List of [Text];
        Colores: List of [Integer];
        NumRecurso: Text;
        NombreRecurso: Text;
        Referencia: Text;
        Campana1: Text;
        Campana2: Text;
        Campana3: Text;
        Titulo: array[3] of Text;
        Rango: array[3] of Text;
        TextoFiltros: Text;
        ColorNumero: Integer;
        TituloInformeLbl: Label 'Plazos recurso';
        NumCaptionLbl: Label 'Nº';
        NombreCaptionLbl: Label 'Nombre';
        RefCaptionLbl: Label 'Ref.';

    /// <summary>
    /// Carga las líneas en memoria y los rótulos de las tres columnas antes de ejecutar el informe.
    /// </summary>
    procedure CargaDatos(
        pNumRecursos: List of [Text];
        pNombres: List of [Text];
        pReferencias: List of [Text];
        pCampanas1: List of [Text];
        pCampanas2: List of [Text];
        pCampanas3: List of [Text];
        pColores: List of [Integer];
        pTitulos: array[3] of Text;
        pRangos: array[3] of Text;
        pFiltros: Text)
    begin
        NumRecursos := pNumRecursos;
        Nombres := pNombres;
        Referencias := pReferencias;
        Campanas1 := pCampanas1;
        Campanas2 := pCampanas2;
        Campanas3 := pCampanas3;
        Colores := pColores;
        CopyArray(Titulo, pTitulos, 1);
        CopyArray(Rango, pRangos, 1);
        TextoFiltros := pFiltros;
    end;
}
