$ErrorActionPreference = 'Stop'
$log = 'C:\inst\BC29-install-extra.log'
"inicio $(Get-Date -Format o)" | Set-Content $log
. 'C:\Program Files\Microsoft Dynamics NAV\290\Service\NavAdminTool.ps1'
$apps = @(
    'C:\inst\BC29-Apps-Local\Andreu Serra_Irpf_1.0.0.7.app',
    'C:\inst\BC29-Apps-Local\Andreu Serra By Malla_Utilidades_1.0.2.6.app',
    'C:\inst\BC29-Apps-Local\Andreu by Malla_AIbc_1.0.0.14.app'
)
foreach ($path in $apps) {
    $info = Get-NAVAppInfo -Path $path
    "publicando $($info.Name) $($info.Version)" | Add-Content $log
    Publish-NAVApp -ServerInstance BC290 -Path $path -SkipVerification
    Sync-NAVApp -ServerInstance BC290 -Tenant default -Name $info.Name -Version $info.Version
    $installed = @(Get-NAVAppInfo -ServerInstance BC290 -Tenant default -Name $info.Name -TenantSpecificProperties -ErrorAction SilentlyContinue)
    $dataVersion = [version]'0.0.0.0'
    foreach ($row in $installed) {
        if ($row.ExtensionDataVersion -and ([version]$row.ExtensionDataVersion -gt $dataVersion)) {
            $dataVersion = [version]$row.ExtensionDataVersion
        }
    }
    if ($dataVersion -gt [version]'0.0.0.0' -and $dataVersion -lt [version]$info.Version) {
        "actualizando $($info.Name) $dataVersion" | Add-Content $log
        Start-NAVAppDataUpgrade -ServerInstance BC290 -Tenant default -Name $info.Name -Version $info.Version
    }
    else {
        "instalando $($info.Name)" | Add-Content $log
        Install-NAVApp -ServerInstance BC290 -Tenant default -Name $info.Name -Version $info.Version
    }
    "ok $($info.Name)" | Add-Content $log
}
"fin $(Get-Date -Format o)" | Add-Content $log
