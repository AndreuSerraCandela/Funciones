$ErrorActionPreference = 'Stop'
$log = 'C:\inst\BC29-personal-forcesync.log'
"inicio $(Get-Date -Format o)" | Set-Content $log
. 'C:\Program Files\Microsoft Dynamics NAV\290\Service\NavAdminTool.ps1'
try {
    Sync-NAVApp -ServerInstance BC290 -Tenant default -Name 'Personal' -Version '1.0.1.14' -Mode ForceSync
    "forcesync ok $(Get-Date -Format o)" | Add-Content $log
}
catch {
    "forcesync error $($_.Exception.Message)" | Add-Content $log
    throw
}
