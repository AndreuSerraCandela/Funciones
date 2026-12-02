pageextension 80013 "Lineas fijacion lona" extends "SubPage ordenes fijación"
{
    layout
    {
        addafter("Guardar o Tirar")
        {
            field("Orden fijación origen"; Rec."Orden lona origen")
            {
                ApplicationArea = All;
                ToolTip = 'Orden de la que procede la lona que se coloca en esta línea. Vacío si la lona es nueva o sale del almacén.';
            }
            field("Reserva fijación origen"; Rec."Reserva lona origen")
            {
                ApplicationArea = All;
                ToolTip = 'Línea de la que procede la lona que se coloca aquí.';
            }
        }
    }
}
