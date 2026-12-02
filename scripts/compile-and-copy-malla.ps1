# Compila Funciones con alc.exe y copia una sola vez a C:\apps\Malla (buzón normal).
$ErrorActionPreference = 'Stop'
$WorkspaceFolder = Split-Path $PSScriptRoot -Parent
if (-not (Test-Path (Join-Path $WorkspaceFolder 'app.json'))) {
    $WorkspaceFolder = 'C:\Users\Andres\Source\Bc\Funciones'
}
# Si el worktree provisional va atrasado, compilar desde el repo principal (código 1.0.5.64+).
$mainRepo = 'C:\Users\Andres\Source\Bc\Funciones'
if ((Test-Path (Join-Path $mainRepo 'app.json')) -and (Test-Path (Join-Path $WorkspaceFolder 'app.json'))) {
    $wtVer = (Get-Content (Join-Path $WorkspaceFolder 'app.json') -Raw | ConvertFrom-Json).version
    $mainVer = (Get-Content (Join-Path $mainRepo 'app.json') -Raw | ConvertFrom-Json).version
    if ([version]$mainVer -gt [version]$wtVer) { $WorkspaceFolder = $mainRepo }
}
$appJsonPath = Join-Path $WorkspaceFolder 'app.json'
$appJson = Get-Content $appJsonPath -Raw | ConvertFrom-Json
$appFileName = "$($appJson.publisher)_$($appJson.name)_$($appJson.version).app"
$alcPattern = Join-Path $env:USERPROFILE '.cursor\extensions\ms-dynamics-smb.al-*\bin\win32\alc.exe'
$alc = (Get-Item $alcPattern | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
$packages = Join-Path $WorkspaceFolder '.alpackages'
Write-Host "Compilando $($appJson.version) en $WorkspaceFolder con $alc ..."
& $alc /project:"$WorkspaceFolder" /packagecachepath:"$packages"
if ($LASTEXITCODE -ne 0) { throw "alc.exe falló con código $LASTEXITCODE" }
$sourcePath = Join-Path $WorkspaceFolder $appFileName
if (-not (Test-Path $sourcePath)) { throw "No se generó $sourcePath" }
$destFolder = 'C:\apps\Malla'
if (-not (Test-Path $destFolder)) { New-Item -ItemType Directory -Path $destFolder -Force | Out-Null }
$destPath = Join-Path $destFolder $appFileName
Copy-Item -Path $sourcePath -Destination $destPath -Force
Write-Host "OK: $appFileName -> $destFolder"
Get-Item $destPath | Select-Object FullName, Length, LastWriteTime