# Synthetic-only disposable GitHub hosted Windows runner.
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true' -or $env:RUNNER_OS -ne 'Windows') {
    throw 'This QA script is restricted to a disposable Windows Actions runner.'
}
$root = Join-Path $env:PUBLIC ('ms-recovery-qa-' + [guid]::NewGuid().ToString('N'))
$name = 'msqa' + [guid]::NewGuid().ToString('N').Substring(0,12)
$created = $false
$sid = $null
try {
    $secret = ConvertTo-SecureString ('Qa!9' + [guid]::NewGuid().ToString('N') + [guid]::NewGuid().ToString('N')) -AsPlainText -Force
    $user = New-LocalUser -Name $name -Password $secret -Description 'Disposable synthetic MeetingSplit QA'
    $created = $true
    $sid = $user.SID.Value
    $credential = [pscredential]::new((".\" + $name), $secret)
    New-Item -ItemType Directory -Path $root | Out-Null
    & icacls.exe $root /grant ("*"+$sid+":(OI)(CI)M") | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Cannot grant disposable account workspace access' }
    New-Item -ItemType Directory -Path (Join-Path $root 'qa') | Out-Null
    foreach ($file in @('run_cross_account_recovery.py','portable_recovery_envelope.py','encrypted_atomic_publication.py','streaming_encrypted_container.py','windows_cng_storage_probe.py')) {
        Copy-Item (Join-Path 'qa' $file) (Join-Path (Join-Path $root 'qa') $file)
    }
    Copy-Item 'qa-transfer' (Join-Path $root 'qa-transfer') -Recurse
    $python = (Get-Command python.exe -ErrorAction Stop).Source
    if ((Get-Service seclogon).Status -ne 'Running') { Start-Service seclogon }
    $stdout = Join-Path $root 'result.stdout'
    $stderr = Join-Path $root 'result.stderr'
    $process = Start-Process -FilePath $python -ArgumentList @('-B','-m','qa.run_cross_account_recovery','restore','qa-transfer') -Credential $credential -LoadUserProfile -WorkingDirectory $root -RedirectStandardOutput $stdout -RedirectStandardError $stderr -Wait -PassThru
    if (Test-Path $stdout) { Get-Content $stdout }
    if ($process.ExitCode -ne 0) {
        if (Test-Path $stderr) { Get-Content $stderr }
        throw "Distinct-account restore failed: exit $($process.ExitCode)"
    }
} finally {
    if ($created) {
        Remove-LocalUser -Name $name -ErrorAction Stop
    }
    if (Test-Path -LiteralPath $root) { Remove-Item -LiteralPath $root -Recurse -Force }
}
