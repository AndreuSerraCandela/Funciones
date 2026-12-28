$ErrorActionPreference = 'Stop'
$log = 'C:\inst\BC29-appinfo.txt'
. 'C:\Program Files\Microsoft Dynamics NAV\290\Service\NavAdminTool.ps1'
$apps = @(Get-NAVAppInfo -ServerInstance BC290 -Tenant default -Name 'Business Foundation' -TenantSpecificProperties)
"count=$($apps.Count)" | Set-Content $log
foreach ($app in $apps) {
    "----" | Add-Content $log
    $app | Format-List * | Out-String | Add-Content $log
}
