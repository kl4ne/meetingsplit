param(
    [Parameter(Mandatory=$true)][ValidateSet('AddAndWait','Remove')][string]$Action,
    [string]$RequestPath,
    [string]$RecordPath
)
$ErrorActionPreference='Stop'
$NamePattern='^MeetingSplit-Community1-QA-[a-f0-9]{32}-(venv|base)$'

function Read-Record([string]$Path) {
    if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { return @() }
    $names=@([IO.File]::ReadAllLines($Path) | ForEach-Object { $_.Trim() } | Where-Object { $_ })
    foreach ($name in $names) { if ($name -notmatch $NamePattern) { throw 'firewall-qa-id.txt no válido; no se toca ninguna regla.' } }
    return @($names | Select-Object -Unique)
}
function Remove-ExactRules([string[]]$Names) {
    foreach ($name in $Names) {
        if ($name -notmatch $NamePattern) { throw 'Nombre de regla no autorizado.' }
        foreach ($rule in @(Get-NetFirewallRule -Name $name -ErrorAction SilentlyContinue)) {
            Remove-NetFirewallRule -InputObject $rule -ErrorAction Stop
        }
    }
}
function Cleanup-And-Record([string[]]$Names,[string]$Path) {
    Remove-ExactRules $Names
    if (Test-Path -LiteralPath $Path) { Remove-Item -LiteralPath $Path -Force }
}

if ($Action -eq 'Remove') {
    try {
        $names=Read-Record $RecordPath
        Remove-ExactRules $names
        if (Test-Path -LiteralPath $RecordPath) { Remove-Item -LiteralPath $RecordPath -Force }
        Write-Output 'Reglas QA retiradas.'
        exit 0
    } catch { Write-Error $_; exit 1 }
}

$req=$null
$record=$null
$ruleNames=@()
try {
    $req=Get-Content -LiteralPath $RequestPath -Raw | ConvertFrom-Json
    $record=[IO.Path]::GetFullPath([string]$req.record_path)
    $ready=[IO.Path]::GetFullPath([string]$req.ready_path)
    $done=[IO.Path]::GetFullPath([string]$req.done_path)
    $clean=[IO.Path]::GetFullPath([string]$req.clean_path)
    $errorPath=[IO.Path]::GetFullPath([string]$req.error_path)
    $prefix=[string]$req.rule_prefix
    if ($prefix -notmatch '^MeetingSplit-Community1-QA-[a-f0-9]{32}$') { throw 'Identificador QA inválido.' }

    $old=Read-Record $record
    Remove-ExactRules $old
    if (Test-Path -LiteralPath $record) { Remove-Item -LiteralPath $record -Force }

    $python=[IO.Path]::GetFullPath([string]$req.python_exe)
    $base=[IO.Path]::GetFullPath([string]$req.base_exe)
    foreach ($path in @($python,$base)) {
        if (!(Test-Path -LiteralPath $path -PathType Leaf) -or [IO.Path]::GetFileName($path) -ne 'python.exe') { throw 'No se encontró el ejecutable Python esperado.' }
    }
    if (@(Get-NetFirewallProfile -PolicyStore ActiveStore | Where-Object { -not $_.Enabled }).Count -gt 0) { throw 'Windows Firewall debe estar habilitado en todos los perfiles.' }

    $ruleNames=@("$prefix-venv","$prefix-base")
    [IO.File]::WriteAllLines($record,$ruleNames,(New-Object System.Text.UTF8Encoding($false)))
    try {
        $paths=@($python,$base)
        for ($i=0;$i -lt 2;$i++) {
            New-NetFirewallRule -Name $ruleNames[$i] -DisplayName $ruleNames[$i] -Direction Outbound -Action Block -Enabled True -Profile Any -Program $paths[$i] | Out-Null
            $active=Get-NetFirewallRule -PolicyStore ActiveStore -Name $ruleNames[$i] -ErrorAction Stop
            if ($active.Enabled -ne 'True' -or $active.Action -ne 'Block' -or $active.Direction -ne 'Outbound') { throw 'No se pudo verificar el bloqueo de salida.' }
        }
        Set-Content -LiteralPath $ready -Value 'READY' -Encoding ascii
        $timeout=[int]$req.timeout_seconds
        if ($timeout -lt 60 -or $timeout -gt 2400) { $timeout=2100 }
        $deadline=(Get-Date).AddSeconds($timeout)
        while (!(Test-Path -LiteralPath $done) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 500 }
        if (!(Test-Path -LiteralPath $done)) { throw 'Tiempo máximo alcanzado; se retirarán las reglas.' }
        Remove-ExactRules $ruleNames
        if (Test-Path -LiteralPath $record) { Remove-Item -LiteralPath $record -Force }
        Set-Content -LiteralPath $clean -Value 'CLEAN' -Encoding ascii
        exit 0
    } catch {
        $mainError=$_.Exception.Message
        $cleanupError=$null
        try { Remove-ExactRules $ruleNames } catch { $cleanupError=$_.Exception.Message }
        if (!$cleanupError -and (Test-Path -LiteralPath $record)) {
            try { Remove-Item -LiteralPath $record -Force } catch { $cleanupError=$_.Exception.Message }
        }
        $message=$mainError
        if ($cleanupError) { $message += ' | ERROR DE LIMPIEZA: '+$cleanupError+' | El registro se conserva para Restaurar_Red_QA.cmd.' }
        if ($req.error_path) { try { Set-Content -LiteralPath $req.error_path -Value $message -Encoding utf8 } catch {} }
        Write-Error $message
        exit 1
    }
} catch {
    $message=$_.Exception.Message
    if ($req -and $req.error_path) { try { Set-Content -LiteralPath $req.error_path -Value $message -Encoding utf8 } catch {} }
    Write-Error $message
    exit 1
}
