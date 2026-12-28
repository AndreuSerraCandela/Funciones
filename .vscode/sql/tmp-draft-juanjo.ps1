$ErrorActionPreference = 'Stop'
$msgPath = 'C:\Users\Andres\AppData\Local\Temp\MEJORAS NAV (1).msg'
$outlook = New-Object -ComObject Outlook.Application
$ns = $outlook.GetNamespace('MAPI')

$source = $null
$inbox = $ns.GetDefaultFolder(6)
$items = $inbox.Items
$items.Sort('[ReceivedTime]', $true)
foreach ($item in $items) {
    try {
        if ($item.Subject -eq 'MEJORAS NAV' -and $item.SenderEmailAddress -like '*juanjosilva*') {
            $source = $item
            break
        }
    } catch {}
}

if (-not $source) {
    $source = $ns.OpenSharedItem($msgPath)
}

$reply = $source.Reply()
$reply.Body = @"
Hola Juanjo.

Ya están preparadas las mejoras que pediste:

1. Líneas de pedidos de compra de artículos. En el buscador aparece la lista "Líneas pedidos de compra (artículos)", con pedido, proveedor, artículo, cantidad y pendiente de recibir. Desde la línea se abre el pedido.

2. Actualización diaria de intercambios. La cola Fpr, que ya se ejecuta en Malla Publicidad, actualiza los intercambios cada día con el filtro de fecha 01/01/12..31/12/28.

3. Saldo de intercambio en el pedido de compra. En el pedido sale el saldo del resumen del intercambio del proveedor. Si el proveedor no tiene intercambio, muestra 0. El mismo saldo está en detalles, junto a documentos entrantes.

4. Informe de intercambio. En InformesPy está el informe "Resumen intercambio", con clasificación, código, nombre, fecha y saldo, además del desglose de cliente, proveedor, contratos, albaranes y pedidos. Deja fuera los saldos a cero.

5. Ocultar un intercambio. En la ficha de intercambio hay la casilla "Ocultar en listado". Si está marcada, ese intercambio no sale en el resumen ni en el informe.

6. Responder al correo del pedido. En el pedido de compra está la acción "Responder correo del pedido". Abre el editor con el escenario Pedido compra, dirigido al correo del proveedor o del contacto.

Las versiones quedan en el buzón para publicarse: Malla Wave 2.0 2.1.9.9 y Funciones 1.0.5.76. El informe usa la marca de ocultar, así que conviene abrirlo cuando esas versiones ya estén instaladas.

Un saludo.
Andreu
"@

# Keep the original signature Outlook appends under the reply text if present.
$reply.Save()
Write-Output ("DRAFT_SAVED subject=" + $reply.Subject + " to=" + $reply.To)
