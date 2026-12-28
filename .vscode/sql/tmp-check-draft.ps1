$outlook = New-Object -ComObject Outlook.Application
$ns = $outlook.GetNamespace('MAPI')
$drafts = $ns.GetDefaultFolder(16)
$items = $drafts.Items
$items.Sort('[LastModificationTime]', $true)
$found = 0
foreach ($item in $items) {
    if ($item.Subject -eq 'RE: MEJORAS NAV') {
        Write-Output ("FOUND to=" + $item.To + " saved=" + $item.LastModificationTime)
        $found++
        if ($found -ge 3) { break }
    }
}
if ($found -eq 0) { Write-Output 'NOT_FOUND' }
