$ErrorActionPreference = 'Stop'
Start-Transcript -Path 'C:\inst\BC29-migracion.log' -Force
try {
    & "$PSScriptRoot\Migracion-Local.ps1" -Resume
}
finally {
    Stop-Transcript
}
