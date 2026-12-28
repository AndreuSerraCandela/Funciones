$outlook = New-Object -ComObject Outlook.Application
$ns = $outlook.GetNamespace('MAPI')
$drafts = $ns.GetDefaultFolder(16)
$items = $drafts.Items
$items.Sort('[LastModificationTime]', $true)
foreach ($item in $items) {
    if ($item.Subject -eq 'RE: MEJORAS NAV' -and $item.To -like '*juanjosilva*') {
        $body = [string]$item.Body
        $old = 'Las versiones quedan en el buzón para publicarse: Malla Wave 2.0 2.1.9.9 y Funciones 1.0.5.76. El informe usa la marca de ocultar, así que conviene abrirlo cuando esas versiones ya estén instaladas.'
        $new = 'Las versiones quedan en cola para el cierre de las 21:10: Malla Wave 2.0 2.1.9.9 y Funciones 1.0.5.76. El informe usa la marca de ocultar, así que conviene abrirlo cuando esas versiones ya estén instaladas.'
        if ($body.Contains($old)) {
            $item.Body = $body.Replace($old, $new)
            $item.Save()
            Write-Output 'DRAFT_UPDATED'
        } else {
            Write-Output 'TEXT_NOT_FOUND'
        }
        break
    }
}
