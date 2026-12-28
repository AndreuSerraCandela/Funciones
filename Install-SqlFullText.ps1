$log = 'C:\inst\SQL-FullText.log'
"inicio $(Get-Date -Format o)" | Set-Content $log
Stop-Service 'MicrosoftDynamicsNavServer$BC290' -Force -ErrorAction SilentlyContinue
"BC290 parado $(Get-Date -Format o)" | Add-Content $log
$setup = 'D:\setup.exe'
if (-not (Test-Path $setup)) { "no hay D:\setup.exe" | Add-Content $log; exit 2 }
& $setup /q /ACTION=Install /FEATURES=FullText /INSTANCENAME=SQL2022 /IACCEPTSQLSERVERLICENSETERMS /UpdateEnabled=True
"setup exit=$LASTEXITCODE $(Get-Date -Format o)" | Add-Content $log
Get-Service 'MSSQL$SQL2022' | ForEach-Object { "sql $($_.Status)" } | Add-Content $log
if ((Get-Service 'MSSQL$SQL2022').Status -ne 'Running') {
    Start-Service 'MSSQL$SQL2022'
    "sql arrancado $(Get-Date -Format o)" | Add-Content $log
}
Start-Service 'MicrosoftDynamicsNavServer$BC290'
"BC290 arrancado $(Get-Date -Format o)" | Add-Content $log
