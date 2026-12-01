$ErrorActionPreference = 'Stop'
$ws = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if (Test-Path (Join-Path $PSScriptRoot '..\app.json')) {
    $ws = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
}
$ws = 'C:\Users\Andres\Source\Python\AutoCursor\data\chat-drafts\worktrees\104826d662d843fc835432a0c7a5ffd7'
$srcCu = 'C:\Users\Andres\Source\Bc\Funciones\src\codeunit'
Copy-Item (Join-Path $srcCu 'ContAlb.Al') (Join-Path $ws 'src\codeunit\ContAlb.Al') -Force
Copy-Item (Join-Path $srcCu 'DesgloseReservasSimple.al') (Join-Path $ws 'src\codeunit\DesgloseReservasSimple.al') -Force

$alc = 'C:\Users\Andres\.cursor\extensions\ms-dynamics-smb.al-17.0.2273547\bin\win32\alc.exe'
& $alc /project:"$ws" /packagecachepath:"$ws\.alpackages"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$ver = (Get-Content (Join-Path $ws 'app.json') -Raw | ConvertFrom-Json).version
$appName = "Grupo Malla by Andreu_Funciones_$ver.app"
$srcApp = Join-Path $ws $appName
$dest = Join-Path 'C:\apps\Malla' $appName
Copy-Item $srcApp $dest -Force
Write-Output "OK: $dest"