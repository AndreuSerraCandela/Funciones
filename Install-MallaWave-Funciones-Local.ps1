$ErrorActionPreference = 'Stop'
$log = 'C:\inst\BC29-install-malla-funciones.log'
"inicio $(Get-Date -Format o)" | Set-Content $log
. 'C:\Program Files\Microsoft Dynamics NAV\290\Service\NavAdminTool.ps1'
$apps = @(
    'C:\inst\BC29-Apps-Local\Grupo Malla by Andreu_Malla Wave 2.0_2.1.9.10.app',
    'C:\inst\BC29-Apps-Local\Grupo Malla by Andreu_Funciones_1.0.5.75.app'
)
foreach ($path in $apps) {
    $info = Get-NAVAppInfo -Path $path
    "publicando $($info.Name) $($info.Version)" | Add-Content $log
    Publish-NAVApp -ServerInstance BC290 -Path $path -SkipVerification
    Sync-NAVApp -ServerInstance BC290 -Tenant default -Name $info.Name -Version $info.Version
    $rows = @(Get-NAVAppInfo -ServerInstance BC290 -Tenant default -Name $info.Name -TenantSpecificProperties -ErrorAction SilentlyContinue)
    $dataVersion = [version]'0.0.0.0'
    foreach ($row in $rows) {
        if ($row.ExtensionDataVersion -and ([version]$row.ExtensionDataVersion -gt $dataVersion)) {
            $dataVersion = [version]$row.ExtensionDataVersion
        }
    }
    if ($dataVersion -gt [version]'0.0.0.0' -and $dataVersion -lt [version]$info.Version) {
        "actualizando $($info.Name) $dataVersion -> $($info.Version)" | Add-Content $log
        Start-NAVAppDataUpgrade -ServerInstance BC290 -Tenant default -Name $info.Name -Version $info.Version
    }
    else {
        "instalando $($info.Name) datos=$dataVersion" | Add-Content $log
        Install-NAVApp -ServerInstance BC290 -Tenant default -Name $info.Name -Version $info.Version
    }
    "ok $($info.Name) $($info.Version)" | Add-Content $log
}
"fin $(Get-Date -Format o)" | Add-Content $log
