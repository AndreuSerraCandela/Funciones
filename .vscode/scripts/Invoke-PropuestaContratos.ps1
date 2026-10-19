#Requires -Version 5.1
<#
.SYNOPSIS
  Invoca Utilidades.Procesos.PropuestaContrato por OData V4 (servicio publicado Utilidades).

.INPUT
  .vscode/sql/contratos-sin-fv-creada-facturacion-true.tsv (93 contratos)

.PARAMETER BaseUrl
  Raíz BC, p. ej. https://bc270.malla.es/powerbi

.PARAMETER ServiceName
  Nombre del web service OData (publicación codeunit Procesos). Por defecto: Utilidades.

.PARAMETER Credential
  Usuario BC (Basic). Si no se pasa, se usa BC_USER / BC_PASSWORD de bc.local.env o solicita.

.PARAMETER WhatIf
  Solo lista URLs; no llama.

.PARAMETER DelayMs
  Pausa entre contratos (evitar saturar sesiones BC).
#>
param(
    [string] $InputTsv = (Join-Path $PSScriptRoot '..\sql\contratos-sin-fv-creada-facturacion-true.tsv'),
    [string] $BaseUrl = 'https://bc270.malla.es/powerbi',
    [string] $ServiceName = 'Utilidades',
    [System.Management.Automation.PSCredential] $Credential,
    [switch] $WhatIf,
    [int] $DelayMs = 500,
    [string] $LogCsv = (Join-Path $PSScriptRoot '..\sql\propuesta-contrato-resultados.csv')
)

function Get-BcCredential {
    if ($Credential) { return $Credential }
    $envFile = Join-Path $PSScriptRoot '..\db.local.env'
    if (-not (Test-Path $envFile)) {
        $envFile = Join-Path $PSScriptRoot '..\bc.local.env'
    }
    $user = $env:BC_USER
    $pass = $env:BC_PASSWORD
    if (Test-Path $envFile) {
        Get-Content $envFile | ForEach-Object {
            if ($_ -match '^\s*BC_USER\s*=\s*(.+)\s*$') { $user = $Matches[1].Trim() }
            if ($_ -match '^\s*BC_PASSWORD\s*=\s*(.+)\s*$') { $pass = $Matches[1].Trim() }
        }
    }
    if ($user -and $pass) {
        $sec = ConvertTo-SecureString $pass -AsPlainText -Force
        return [PSCredential]::new($user, $sec)
    }
    return Get-Credential -Message 'Usuario BC (POWERBI / bc270.malla.es)'
}

function Invoke-PropuestaContrato {
    param([string] $Company, [string] $ContratoNo, [System.Management.Automation.PSCredential] $Cred)
    # OData V4: Action unbound; empresa con cabecera Company (on-prem POWERBI)
    $uri = "$BaseUrl/ODataV4/${ServiceName}_PropuestaContrato"
    $body = @{ contratoNo = $ContratoNo } | ConvertTo-Json -Compress
    if ($WhatIf) {
        return [PSCustomObject]@{ Empresa = $Company; Contrato = $ContratoNo; Uri = $uri; Resultado = 'WhatIf'; Ok = $true }
    }
    try {
        $headers = @{ Company = $Company }
        $resp = Invoke-RestMethod -Uri $uri -Method Post -Credential $Cred -Headers $headers -Body $body -ContentType 'application/json' -TimeoutSec 180
        $text = if ($null -ne $resp.value) { [string]$resp.value } elseif ($resp -is [string]) { $resp } else { ($resp | ConvertTo-Json -Compress) }
        $ok = $text -like 'OK:*'
        return [PSCustomObject]@{ Empresa = $Company; Contrato = $ContratoNo; Uri = $uri; Resultado = $text; Ok = $ok }
    }
    catch {
        $msg = $_.Exception.Message
        if ($_.ErrorDetails.Message) { $msg = $_.ErrorDetails.Message }
        return [PSCustomObject]@{ Empresa = $Company; Contrato = $ContratoNo; Uri = $uri; Resultado = $msg; Ok = $false }
    }
}

if (-not (Test-Path $InputTsv)) { throw "No existe: $InputTsv" }

$header = @('Empresa', 'Contrato', 'Cliente', 'BorradoresSinFV', 'LineasPropuesta')
$rows = Import-Csv -Path $InputTsv -Delimiter "`t" -Header $header -Encoding UTF8 |
    Where-Object { $_.Empresa -in @('Grepsa', 'Malla Publicidad') -and $_.Contrato }

Write-Host "Contratos a procesar: $($rows.Count)"
$cred = Get-BcCredential
$results = @()
$i = 0
foreach ($row in $rows) {
    $i++
    Write-Host "[$i/$($rows.Count)] $($row.Empresa) $($row.Contrato)"
    $results += Invoke-PropuestaContrato -Company $row.Empresa -ContratoNo $row.Contrato.Trim() -Cred $cred
    if ($DelayMs -gt 0) { Start-Sleep -Milliseconds $DelayMs }
}

$results | Export-Csv -Path $LogCsv -NoTypeInformation -Encoding UTF8
$ok = ($results | Where-Object Ok).Count
$ko = ($results | Where-Object { -not $Ok }).Count
Write-Host "Fin. OK=$ok Error=$ko Log=$LogCsv"
