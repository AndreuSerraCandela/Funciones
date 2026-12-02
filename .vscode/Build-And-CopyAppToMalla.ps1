param(
    [Parameter(Mandatory = $true)]
    [string]$WorkspaceFolder,
    [switch]$Urgent
)

$destFolder = 'C:\apps\Malla'
if ($Urgent) {
    $destFolder = Join-Path $destFolder '_urgent'
    Write-Warning 'Copia URGENTE: publish inmediato en BC. No usar -Urgent salvo peticion explicita del usuario.'
}
$appJsonPath = Join-Path $WorkspaceFolder 'app.json'
$appJson = Get-Content $appJsonPath -Raw | ConvertFrom-Json
$appFileName = "$($appJson.publisher)_$($appJson.name)_$($appJson.version).app"
$sourcePath = Join-Path $WorkspaceFolder $appFileName
$destPath = Join-Path $destFolder $appFileName

$alcPattern = Join-Path $env:USERPROFILE '.cursor\extensions\ms-dynamics-smb.al-*\bin\win32\alc.exe'
if (Test-Path $alcPattern) {
    $alc = (Get-Item $alcPattern | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
    $packages = Join-Path $WorkspaceFolder '.alpackages'
    Write-Host "Compilando con $alc ..."
    & $alc /project:"$WorkspaceFolder" /packagecachepath:"$packages"
    if ($LASTEXITCODE -ne 0) {
        Write-Error "alc.exe falló con código $LASTEXITCODE"
        exit 1
    }
}

Write-Host "Esperando paquete $appFileName (AL: Package si no compiló alc)..."

# Esperar a que AL: Package genere el .app en la raíz del proyecto (máx. 100 s)
$timeoutSeconds = 100
$elapsed = 0
while ($elapsed -lt $timeoutSeconds) {
    if (Test-Path $sourcePath) {
        Start-Sleep -Seconds 2
        break
    }
    Start-Sleep -Seconds 1
    $elapsed++
}

if (-not (Test-Path $sourcePath)) {
    Write-Error "No se encontró $appFileName en $WorkspaceFolder tras $timeoutSeconds s. Comprueba que AL: Package terminó sin errores."
    exit 1
}

if (-not (Test-Path $destFolder)) {
    New-Item -ItemType Directory -Path $destFolder -Force | Out-Null
}

Copy-Item -Path $sourcePath -Destination $destPath -Force
Write-Host "Paquete generado y copiado: $appFileName -> $destFolder"