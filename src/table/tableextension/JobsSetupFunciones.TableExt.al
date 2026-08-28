tableextension 50156 "Jobs Setup Funciones" extends "Jobs Setup"
{
    fields
    {
        field(60150; "Sincronizar Cto. Interempresa"; Boolean)
        {
            Caption = 'Sincronizar contrato interempresa';
            DataClassification = CustomerContent;
        }
        field(60151; "Asignación Prod. Automática"; Boolean)
        {
            Caption = 'Asignación de producción automática';
            DataClassification = CustomerContent;
            ToolTip = 'Si está activado, las producciones relacionadas se asignan automáticamente en proyectos mixtos según tipo de recurso. En proyectos solo de producción se mantiene la asignación manual.';
        }
        field(60152; "Traspaso IC en sesión destino"; Boolean)
        {
            Caption = 'Traspaso interempresa en sesión destino';
            DataClassification = CustomerContent;
            ToolTip = 'Si está activado: crea proyectos IC en sesión destino (Presupuesto) y, al registrar una factura/abono de venta con compra asociada, intenta registrar esa compra en la empresa destino. Si está desactivado se mantiene el comportamiento anterior (buzón / cola ContabilizaInter).';
        }
    }
}
