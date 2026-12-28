# Migracion LOCAL BC 27 -> BC 29 de la base de prueba Malla2009.
# Adaptado de Migracion.txt, que es el procedimiento del servidor real
# 192.168.10.190. Este script no usa esa direccion.
#
# Equipo local:
#   SQL        IAIFMORMATICA\SQL2022
#   Instancia  BC270  ->  BC290
#   Base       Malla2009 (la de este equipo, no la del servidor)
#   DVD        C:\inst\Dynamics.365.BC.55407.ES.DVD
#   Licencia   C:\inst\5112322-BC29.bclicense
#   Web        http://localhost:38080/BC290
#   Depuracion puerto 37049
#
# Ejecutar en una consola de administrador, desde este equipo.
# Los cmdlets de conversion y los posteriores tienen que ser los de BC 29.
#
# Antes de poner $BackupConfirmed = $true:
#   1. Copia de seguridad de la Malla2009 LOCAL.
#   2. Instalar BC 29 sin tocar la base:
#        & 'C:\inst\Dynamics.365.BC.55407.ES.DVD\setup.exe' -quiet -config 'C:\Users\Andres\Source\Bc\Funciones\Install-BC290-Local.xml' -log 'C:\inst\BC290-setup.log'
#      El instalador no deja elegir el puerto de gestion ni el de desarrollo.
#      Este script los pasa a 37045 y 37049 antes de arrancar BC290, para no
#      pisar los puertos 7045 y 7049 de BC270.
#   3. Compilar las extensiones propias con el escenario "local BC290"
#      (copia app.bc29.json encima de app.json) y dejar los .app en
#      C:\inst\BC29-Apps-Local. La version de cada una debe ser mayor que la instalada.
#   4. PopUpBC se compila desde Source\Bc\Popup_BC.
#      B2Bconnector queda fuera: el paquete instalado es runtime 10.0 / application 21.0.
#
# El inventario se lee de la instancia LOCAL BC270 y se guarda en un CSV distinto
# al del servidor real.

param(
    [switch]$Resume
)

$BackupConfirmed = $true
if (-not $BackupConfirmed) {
    throw 'Haz backup de la Malla2009 local y pon $BackupConfirmed = $true.'
}

$ErrorActionPreference = 'Stop'

$OldBcServerInstance = 'BC270'
$NewBcServerInstance = 'BC290'
$TenantId = 'default'
$ApplicationDatabase = 'Malla2009'
$DatabaseServerName = 'IAIFMORMATICA'
$DatabaseInstance = 'SQL2022'
$DatabaseServer = "$DatabaseServerName\$DatabaseInstance"

$DvdRoot = 'C:\inst\Dynamics.365.BC.55407.ES.DVD'
$DvdAppsFolder = Join-Path $DvdRoot 'Applications'
$CustomAppsFolder = 'C:\inst\BC29-Apps-Local'
$InventoryPath = 'C:\inst\BC27-InstalledApps-Local.csv'
$MallaLicense = 'C:\inst\5112322-BC29.bclicense'
# La licencia de cliente 5112322 no permite publicar 'SII Gen. Journal Line'.
# Para publicar se usa la licencia de desarrollo del DVD. Al final se vuelve a cargar la de cliente.
$PublishLicense = 'C:\inst\Dynamics.365.BC.55407.ES.DVD\SQLDemoDatabase\CommApp\Microsoft\Microsoft Dynamics NAV\290\Database\Master.bclicense'
$NavAdminTool29 = 'C:\Program Files\Microsoft Dynamics NAV\290\Service\NavAdminTool.ps1'
$NavAdminTool27 = 'C:\Program Files\Microsoft Dynamics 365 Business Central\270\Service\NavAdminTool.ps1'
$AddinsFolder = Join-Path $DvdRoot 'ServiceTier\PFiles64\Microsoft Dynamics NAV\290\Service\Add-ins'
$WebSettingsPath = 'C:\inetpub\wwwroot\BC290\navsettings.json'

$ManagementPort = 37045
$ClientPort = 37046
$SoapPort = 37047
$ODataPort = 37048
$DeveloperPort = 37049
$PublicWebBaseUrl = 'http://localhost:38080/BC290'

# Version real de los .app de este DVD (no usar 29.0.55407.0: el nombre del DVD es la build).
$NewBcVersion = '29.0.54011.55407'
# Version de plataforma leida en la Malla2009 de este equipo.
$OldBcVersion = '27.0.38460.40242'

$MicrosoftApps = @(
    @{ Name = 'System Application';              Path = "$DvdAppsFolder\System Application\Source\Microsoft_System Application.app" }
    @{ Name = 'Business Foundation';             Path = "$DvdAppsFolder\BusinessFoundation\Source\Microsoft_Business Foundation.app" }
    @{ Name = 'Base Application';                Path = "$DvdAppsFolder\BaseApp\Source\Microsoft_Base Application.app" }
    @{ Name = 'Application';                     Path = "$DvdAppsFolder\Application\Source\Microsoft_Application.app" }
    @{ Name = 'AMC Banking 365 Fundamentals';    Path = "$DvdAppsFolder\AMCBanking365Fundamentals\Source\Microsoft_AMC Banking 365 Fundamentals.app" }
    @{ Name = 'Company Hub';                     Path = "$DvdAppsFolder\CompanyHub\Source\Microsoft_Company Hub.app" }
    @{ Name = 'Email - Outlook REST API';        Path = "$DvdAppsFolder\Email - Outlook REST API\Source\Microsoft_Email - Outlook REST API.app" }
    @{ Name = 'Email - Microsoft 365 Connector'; Path = "$DvdAppsFolder\Email - Microsoft 365 Connector\Source\Microsoft_Email - Microsoft 365 Connector.app" }
    @{ Name = 'Email - SMTP API';                Path = "$DvdAppsFolder\Email - SMTP API\Source\Microsoft_Email - SMTP API.app" }
    @{ Name = 'Email - SMTP Connector';          Path = "$DvdAppsFolder\Email - SMTP Connector\Source\Microsoft_Email - SMTP Connector.app" }
    @{ Name = 'Essential Business Headlines';    Path = "$DvdAppsFolder\EssentialBusinessHeadlines\Source\Microsoft_Essential Business Headlines.app" }
    @{ Name = 'Late Payment Prediction';         Path = "$DvdAppsFolder\LatePaymentPredictor\Source\Microsoft_Late Payment Prediction.app" }
    @{ Name = 'Recommended Apps';                Path = "$DvdAppsFolder\recommendedapps\source\Microsoft_Recommended Apps.app" }
    @{ Name = 'Sales and Inventory Forecast';    Path = "$DvdAppsFolder\salesandinventoryforecast\source\Microsoft_Sales and Inventory Forecast.app" }
    @{ Name = 'Spanish language (Spain)';        Path = "$DvdAppsFolder\BaseApp\Source\Microsoft_Spanish language (Spain).app" }
)

function Import-BcAdminTool {
    param([Parameter(Mandatory = $true)][string]$ToolPath)
    if (-not (Test-Path $ToolPath)) {
        throw "No existe $ToolPath"
    }
    Remove-Module Microsoft.BusinessCentral.Management, Microsoft.BusinessCentral.Apps.Management -Force -ErrorAction SilentlyContinue
    Import-Module $ToolPath -Force -DisableNameChecking
}

function Get-BcConfigValue {
    param(
        [Parameter(Mandatory = $true)][string]$ServerInstance,
        [Parameter(Mandatory = $true)][string]$KeyName
    )
    $raw = Get-NAVServerConfiguration -ServerInstance $ServerInstance -KeyName $KeyName
    if ($null -eq $raw) { return '' }
    if ($raw -is [string]) { return $raw.Trim() }
    if ($raw.PSObject.Properties.Name -contains 'Value') { return [string]$raw.Value }
    return ([string]$raw).Trim()
}

function Invoke-AppUpgradeOrInstall {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Version
    )
    $infos = @(Get-NAVAppInfo -ServerInstance $NewBcServerInstance -Tenant $TenantId -Name $Name -TenantSpecificProperties -ErrorAction SilentlyContinue)
    $dataVersion = [version]'0.0.0.0'
    foreach ($info in $infos) {
        if ($info.ExtensionDataVersion -and ([version]$info.ExtensionDataVersion -gt $dataVersion)) {
            $dataVersion = [version]$info.ExtensionDataVersion
        }
    }
    if ($dataVersion -ge [version]$Version) {
        Write-Host "Ya en version ${dataVersion}: $Name"
        return
    }
    if ($dataVersion -gt [version]'0.0.0.0') {
        Write-Host "Actualizando $Name $dataVersion -> $Version"
        Start-NAVAppDataUpgrade -ServerInstance $NewBcServerInstance -Tenant $TenantId -Name $Name -Version $Version
        return
    }
    Write-Host "Instalando $Name $Version"
    Install-NAVApp -ServerInstance $NewBcServerInstance -Tenant $TenantId -Name $Name -Version $Version
}

function Get-CustomPackageOrder {
    param($Packages)
    $pending = [System.Collections.Generic.List[object]]::new()
    foreach ($package in $Packages) { $pending.Add($package) }
    $ordered = @()
    while ($pending.Count -gt 0) {
        $ready = @($pending | Where-Object {
            $namesStillPending = @($pending | ForEach-Object Name)
            $unmet = @($_.Dependencies | Where-Object { $namesStillPending -contains $_.Name })
            $unmet.Count -eq 0
        })
        if ($ready.Count -eq 0) {
            throw "No se puede ordenar la publicacion: $($pending.Name -join ', ')"
        }
        $ordered += $ready
        foreach ($item in $ready) { [void]$pending.Remove($item) }
    }
    return $ordered
}

if ($DatabaseServer -match '192\.168\.10\.190') {
    throw 'Este script es solo para el equipo local. No migra 192.168.10.190.'
}
if (-not (Test-Path $NavAdminTool29)) {
    throw 'Instala BC 29 en local (Install-BC290-Local.xml) y crea la instancia BC290 antes de migrar.'
}
if (-not (Test-Path $MallaLicense)) {
    throw "No existe la licencia local $MallaLicense"
}
if (-not (Test-Path $CustomAppsFolder)) {
    throw "Crea $CustomAppsFolder y copia ahi los .app compilados para BC 29."
}
foreach ($app in $MicrosoftApps) {
    if (-not (Test-Path $app.Path)) { throw "No existe $($app.Path)" }
}

# --- Inventario de lo instalado en el BC270 de este equipo ---
if (-not (Test-Path $InventoryPath)) {
    Import-BcAdminTool $NavAdminTool27
    $configuredServer = Get-BcConfigValue -ServerInstance $OldBcServerInstance -KeyName DatabaseServer
    $configuredInstance = Get-BcConfigValue -ServerInstance $OldBcServerInstance -KeyName DatabaseInstance
    $configuredDatabase = Get-BcConfigValue -ServerInstance $OldBcServerInstance -KeyName DatabaseName
    if ($configuredServer -match '192\.168\.10\.190') {
        throw "BC270 apunta a $configuredServer. Este script solo migra la instancia local."
    }
    if ($configuredServer -ne $DatabaseServerName -or $configuredInstance -ne $DatabaseInstance -or $configuredDatabase -ne $ApplicationDatabase) {
        throw "BC270 local no esta en $DatabaseServer / $ApplicationDatabase (tiene $configuredServer\$configuredInstance / $configuredDatabase)."
    }
    Get-NAVAppInfo -ServerInstance $OldBcServerInstance -Tenant $TenantId |
        Select-Object AppId, Name, Publisher, Version |
        Export-Csv $InventoryPath -NoTypeInformation -Encoding UTF8
    Write-Host "Inventario local guardado en $InventoryPath"
}

$installed = Import-Csv $InventoryPath
$customInstalled = @($installed | Where-Object {
    $_.Publisher -ne 'Microsoft' -and
    $_.Publisher -ne 'Diseñador' -and
    $_.Name -notlike 'Designer_*'
})
# CopiarEmpresaTenant no forma parte de esta instalacion.
# B2Bconnector esta compilado para BC 21 (runtime 10.0) y no se instala en BC 29.
$ExcludedAppNames = @('CopiarEmpresaTenant', 'B2Bconnector')
$droppedApps = @($customInstalled | Where-Object { $ExcludedAppNames -contains $_.Name })
$customInstalled = @($customInstalled | Where-Object { $ExcludedAppNames -notcontains $_.Name })

Import-BcAdminTool $NavAdminTool29
$customPackages = @(Get-ChildItem $CustomAppsFolder -Filter *.app | ForEach-Object {
    $info = Get-NAVAppInfo -Path $_.FullName
    [pscustomobject]@{
        AppId        = ([string]$info.AppId).ToLowerInvariant()
        Name         = [string]$info.Name
        Publisher    = [string]$info.Publisher
        Version      = [version]$info.Version
        Path         = $_.FullName
        Dependencies = @($info.Dependencies)
    }
})

$missing = @()
$selectedPackages = @()
foreach ($app in $customInstalled) {
    $appId = ([string]$app.AppId).ToLowerInvariant()
    $package = @($customPackages | Where-Object { $_.AppId -eq $appId })
    if ($package.Count -ne 1) {
        $package = @($customPackages | Where-Object { $_.Name -eq $app.Name -and $_.Publisher -eq $app.Publisher })
    }
    if ($package.Count -ne 1) {
        $missing += "$($app.Publisher) | $($app.Name) $($app.Version) [$($app.AppId)]"
        continue
    }
    if ($package[0].Publisher -ne $app.Publisher -or $package[0].Name -ne $app.Name) {
        Write-Warning "$($app.Name): en BC270 es '$($app.Publisher)' y el .app es '$($package[0].Publisher)'. Se continua por AppId."
    }
    if ($package[0].Version -le [version]$app.Version) {
        throw "$($app.Name): el paquete $($package[0].Version) no es mayor que el instalado $($app.Version)."
    }
    $selectedPackages += $package[0]
}
if ($missing.Count -gt 0) {
    throw ("Faltan .app de BC 29 para:`n" + ($missing -join "`n"))
}

$customPackages = @(Get-CustomPackageOrder $selectedPackages)
Write-Host 'Orden de extensiones propias:'
$customPackages | ForEach-Object { Write-Host " - $($_.Publisher) | $($_.Name) $($_.Version)" }

# --- 1. Preparar el BC270 local. No se despublica: la 29 necesita la version anterior ---
if (-not $Resume) {
Import-BcAdminTool $NavAdminTool27
$configuredServer = Get-BcConfigValue -ServerInstance $OldBcServerInstance -KeyName DatabaseServer
if ($configuredServer -match '192\.168\.10\.190') {
    throw "BC270 apunta a $configuredServer. Se aborta antes de desinstalar extensiones."
}
Get-NAVAppInfo -ServerInstance $OldBcServerInstance -Tenant $TenantId |
    ForEach-Object {
        Uninstall-NAVApp -ServerInstance $OldBcServerInstance -Tenant $TenantId -Name $_.Name -Version $_.Version -Force
    }
Stop-NAVServerInstance -ServerInstance $OldBcServerInstance

# --- 2. Conversion tecnica con los cmdlets de la 29, contra SQL local ---
Import-BcAdminTool $NavAdminTool29
Invoke-NAVApplicationDatabaseConversion -DatabaseServer $DatabaseServer -DatabaseName $ApplicationDatabase

Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName DatabaseServer -KeyValue $DatabaseServerName
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName DatabaseInstance -KeyValue $DatabaseInstance
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName DatabaseName -KeyValue $ApplicationDatabase
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName ManagementServicesPort -KeyValue $ManagementPort
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName ClientServicesPort -KeyValue $ClientPort
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName SOAPServicesPort -KeyValue $SoapPort
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName ODataServicesPort -KeyValue $ODataPort
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName DeveloperServicesPort -KeyValue $DeveloperPort
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName PublicWebBaseUrl -KeyValue $PublicWebBaseUrl
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName EnableTaskScheduler -KeyValue false
}

if (Test-Path $WebSettingsPath) {
    $web = Get-Content $WebSettingsPath -Raw | ConvertFrom-Json
    $node = $web.NAVWebSettings
    if (-not $node) { $node = $web }
    $node.ServerInstance = $NewBcServerInstance
    $node.Server = 'localhost'
    $node.ManagementServicesPort = $ManagementPort
    $node.ClientServicesPort = $ClientPort
    $web | ConvertTo-Json -Depth 10 | Set-Content $WebSettingsPath -Encoding UTF8
}

Restart-NAVServerInstance -ServerInstance $NewBcServerInstance

Import-NAVServerLicense -ServerInstance $NewBcServerInstance -LicenseFile $PublishLicense
Restart-NAVServerInstance -ServerInstance $NewBcServerInstance

# --- 3. Sincronizar la plataforma y publicar ---
Sync-NAVTenant -ServerInstance $NewBcServerInstance -Tenant $TenantId -Mode Sync

$alreadyPublished = @(Get-NAVAppInfo -ServerInstance $NewBcServerInstance)
foreach ($app in $MicrosoftApps) {
    $info = Get-NAVAppInfo -Path $app.Path
    $done = @($alreadyPublished | Where-Object { $_.Name -eq $info.Name -and $_.Version -eq $info.Version })
    if ($done.Count -gt 0) {
        Write-Host "Ya publicada $($info.Name) $($info.Version)"
        continue
    }
    Publish-NAVApp -ServerInstance $NewBcServerInstance -Path $app.Path -SkipVerification
}
foreach ($app in $customPackages) {
    $done = @($alreadyPublished | Where-Object { $_.Name -eq $app.Name -and $_.Version -eq $app.Version })
    if ($done.Count -gt 0) {
        Write-Host "Ya publicada $($app.Name) $($app.Version)"
        continue
    }
    Publish-NAVApp -ServerInstance $NewBcServerInstance -Path $app.Path -SkipVerification
}

# --- 4. Sincronizar el esquema. Sin ForceSync: en la 29 no hace falta ---
foreach ($name in @('System Application', 'Business Foundation', 'Base Application', 'Application')) {
    Sync-NAVApp -ServerInstance $NewBcServerInstance -Tenant $TenantId -Name $name -Version $NewBcVersion
}
foreach ($app in ($MicrosoftApps | Select-Object -Skip 4)) {
    Sync-NAVApp -ServerInstance $NewBcServerInstance -Tenant $TenantId -Name $app.Name -Version $NewBcVersion
}
foreach ($app in $customPackages) {
    Sync-NAVApp -ServerInstance $NewBcServerInstance -Tenant $TenantId -Name $app.Name -Version $app.Version
}

# --- 5. Actualizar datos, en orden de dependencia ---
# La licencia del DVD solo admite 2 empresas reales. La actualizacion recorre todas las empresas de Malla2009.
Import-NAVServerLicense -ServerInstance $NewBcServerInstance -LicenseFile $MallaLicense
Restart-NAVServerInstance -ServerInstance $NewBcServerInstance
foreach ($name in @('System Application', 'Business Foundation', 'Base Application', 'Application')) {
    Invoke-AppUpgradeOrInstall -Name $name -Version $NewBcVersion
}
Get-NAVDataUpgrade -ServerInstance $NewBcServerInstance -Tenant $TenantId -Progress

foreach ($app in ($MicrosoftApps | Select-Object -Skip 4)) {
    Invoke-AppUpgradeOrInstall -Name $app.Name -Version $NewBcVersion
}
foreach ($app in $customPackages) {
    Invoke-AppUpgradeOrInstall -Name $app.Name -Version $app.Version
}
Get-NAVDataUpgrade -ServerInstance $NewBcServerInstance -Tenant $TenantId -Progress

# --- 6. Add-ins del DVD de la 29 ---
Get-ChildItem $AddinsFolder -Recurse -Filter 'Microsoft.Dynamics.Nav.Client.*.zip' | ForEach-Object {
    $addInName = $_.BaseName
    Set-NAVAddIn -ServerInstance $NewBcServerInstance -AddinName $addInName -PublicKeyToken 31bf3856ad364e35 -ResourceFile $_.FullName
}

# --- 7. Retirar las versiones 27 y dejar la instancia operativa ---
# Primero las que nadie usa. Si una version vieja aun es dependencia, se reintenta al quitar al dependiente.
function Unpublish-OldApp {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $true)][string]$Version
    )
    try {
        Unpublish-NAVApp -ServerInstance $NewBcServerInstance -Name $Name -Version $Version -ErrorAction Stop
        Write-Host "Despublicada $Name $Version"
        return 'done'
    }
    catch {
        $msg = $_.Exception.Message
        if ($msg -match 'required by|depend') { return 'blocked' }
        if ($msg -match 'No published extensions match|not published|no publicada|was not found|not found|does not exist|no existe') {
            Write-Host "No estaba publicada $Name $Version"
            return 'done'
        }
        throw
    }
}

# Hay versiones publicadas mas antiguas que la que estaba instalada (Irpf, AIbc, Utilidades, Designer).
# Tambien bloquean la retirada de la version 27.
$keep = @{}
foreach ($app in $MicrosoftApps) { $keep["$($app.Name)|$NewBcVersion"] = $true }
foreach ($app in $customPackages) { $keep["$($app.Name)|$($app.Version)"] = $true }
$oldApps = @()
foreach ($app in @(Get-NAVAppInfo -ServerInstance $NewBcServerInstance)) {
    $key = "$($app.Name)|$($app.Version)"
    if ($keep.ContainsKey($key)) { continue }
    $oldApps += [pscustomobject]@{ Name = [string]$app.Name; Version = [string]$app.Version }
}
$pending = [System.Collections.Generic.List[object]]::new()
foreach ($app in $oldApps) { $pending.Add($app) }
while ($pending.Count -gt 0) {
    $progress = $false
    $still = [System.Collections.Generic.List[object]]::new()
    foreach ($app in @($pending)) {
        $result = Unpublish-OldApp -Name $app.Name -Version $app.Version
        if ($result -eq 'blocked') {
            $still.Add($app)
        }
        else {
            $progress = $true
        }
    }
    if ($still.Count -eq 0) { break }
    if (-not $progress) {
        $list = ($still | ForEach-Object { "$($_.Name) $($_.Version)" }) -join ', '
        throw "No se pueden despublicar porque siguen siendo dependencia: $list"
    }
    $pending = $still
}

Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName SolutionVersionExtension -KeyValue '437dbf0e-84ff-417a-965d-ed2bb9650972'
Set-NAVServerConfiguration -ServerInstance $NewBcServerInstance -KeyName EnableTaskScheduler -KeyValue true
Import-NAVServerLicense -ServerInstance $NewBcServerInstance -LicenseFile $MallaLicense
Restart-NAVServerInstance -ServerInstance $NewBcServerInstance

Write-Host 'Migracion local terminada. Comprueba empresas, permisos y un pedido. BC270 queda parado: Malla2009 ya es de la 29.'
