$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$record=Join-Path $root 'firewall-qa-id.txt'
if (!(Test-Path -LiteralPath $record -PathType Leaf)) {
    Write-Host 'No hay reglas QA registradas pendientes de retirar.' -ForegroundColor Green
    exit 0
}
$script=Join-Path $root 'Firewall_QA.ps1'
$argsLine='-NoProfile -ExecutionPolicy Bypass -File "'+$script+'" -Action Remove -RecordPath "'+$record+'"'
try {
    $proc=Start-Process -FilePath "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -ArgumentList $argsLine -Verb RunAs -WindowStyle Hidden -Wait -PassThru
    if (!$proc -or $proc.ExitCode -ne 0) { throw 'No se pudieron retirar las reglas QA.' }
    Write-Host 'Reglas QA retiradas correctamente.' -ForegroundColor Green
} catch {
    Write-Host ('ERROR: '+$_.Exception.Message) -ForegroundColor Red
    exit 1
}
