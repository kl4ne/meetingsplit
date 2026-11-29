# Offline smoke-test support check: never starts an installer.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'windows_package_version.ps1')
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$versionFile = Join-Path $repoRoot 'desktop/version.py'
$actual = Get-MeetingSplitPackageVersion $versionFile
$build = Get-Content -LiteralPath (Join-Path $repoRoot 'scripts/compilar_windows.bat') -Raw
$match = [regex]::Match($build, '(?m)^set "RELEASE=([0-9]+\.[0-9]+\.[0-9]+)"\r?
$root = Join-Path ([IO.Path]::GetTempPath()) ('meetingsplit-version-test-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $fixture = Join-Path $root 'version.py'
    $good = @(
        @{ text = 'VERSION = "2.3.4"'; expected = '2.3.4' },
        @{ text = "# comment`r`nVERSION = `"12.34.56`"`r`n"; expected = '12.34.56' },
        @{ text = 'VERSION="3.0.0"'; expected = '3.0.0' }
    )
    foreach ($case in $good) {
        [IO.File]::WriteAllText($fixture, $case.text)
        if ((Get-MeetingSplitPackageVersion $fixture) -ne $case.expected) { throw 'Valid version rejected' }
    }
    $bad = @('VERSION = "1.0"', 'VERSION = "1.0.1-rc1"', 'VERSION = "../1.0.1"',
             "# VERSION = `"1.0.1`"", "VERSION = `"1.0.1`"`nVERSION = `"2.0.0`"")
    foreach ($case in $bad) {
        [IO.File]::WriteAllText($fixture, $case)
        $rejected = $false
        try { $null = Get-MeetingSplitPackageVersion $fixture } catch { $rejected = $true }
        if (-not $rejected) { throw 'Invalid/ambiguous version accepted' }
    }
    Remove-Item -LiteralPath $fixture
    $rejected = $false
    try { $null = Get-MeetingSplitPackageVersion $fixture } catch { $rejected = $true }
    if (-not $rejected) { throw 'Missing version file accepted' }

    # Parse the real installer smoke script without running any of its commands.
    $tokens = $null
    $errors = $null
    $null = [System.Management.Automation.Language.Parser]::ParseFile(
        (Join-Path $PSScriptRoot 'windows_installer_smoke.ps1'), [ref]$tokens, [ref]$errors)
    if ($errors.Count -ne 0) { throw ($errors | Out-String) }
    $smoke = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'windows_installer_smoke.ps1') -Raw
    if (-not $smoke.Contains('Get-MeetingSplitPackageVersion') -or
        -not $smoke.Contains('MeetingSplit_Setup_v$versionTask.exe') -or
        -not $smoke.Contains('$checkTask.version -ne $versionTask')) {
        throw 'Smoke test no longer uses canonical version'
    }
    Write-Output 'PASS: 10 version/fixture checks plus syntax and wiring; no installer launched.'
} finally {
    Remove-Item -LiteralPath $root -Recurse -Force
}
)
if (-not $match.Success -or $actual -ne $match.Groups[1].Value) { throw "Desktop and build versions differ: $actual" }
$root = Join-Path ([IO.Path]::GetTempPath()) ('meetingsplit-version-test-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $fixture = Join-Path $root 'version.py'
    $good = @(
        @{ text = 'VERSION = "2.3.4"'; expected = '2.3.4' },
        @{ text = "# comment`r`nVERSION = `"12.34.56`"`r`n"; expected = '12.34.56' },
        @{ text = 'VERSION="3.0.0"'; expected = '3.0.0' }
    )
    foreach ($case in $good) {
        [IO.File]::WriteAllText($fixture, $case.text)
        if ((Get-MeetingSplitPackageVersion $fixture) -ne $case.expected) { throw 'Valid version rejected' }
    }
    $bad = @('VERSION = "1.0"', 'VERSION = "1.0.1-rc1"', 'VERSION = "../1.0.1"',
             "# VERSION = `"1.0.1`"", "VERSION = `"1.0.1`"`nVERSION = `"2.0.0`"")
    foreach ($case in $bad) {
        [IO.File]::WriteAllText($fixture, $case)
        $rejected = $false
        try { $null = Get-MeetingSplitPackageVersion $fixture } catch { $rejected = $true }
        if (-not $rejected) { throw 'Invalid/ambiguous version accepted' }
    }
    Remove-Item -LiteralPath $fixture
    $rejected = $false
    try { $null = Get-MeetingSplitPackageVersion $fixture } catch { $rejected = $true }
    if (-not $rejected) { throw 'Missing version file accepted' }

    # Parse the real installer smoke script without running any of its commands.
    $tokens = $null
    $errors = $null
    $null = [System.Management.Automation.Language.Parser]::ParseFile(
        (Join-Path $PSScriptRoot 'windows_installer_smoke.ps1'), [ref]$tokens, [ref]$errors)
    if ($errors.Count -ne 0) { throw ($errors | Out-String) }
    $smoke = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'windows_installer_smoke.ps1') -Raw
    if (-not $smoke.Contains('Get-MeetingSplitPackageVersion') -or
        -not $smoke.Contains('MeetingSplit_Setup_v$versionTask.exe') -or
        -not $smoke.Contains('$checkTask.version -ne $versionTask')) {
        throw 'Smoke test no longer uses canonical version'
    }
    Write-Output 'PASS: 10 version/fixture checks plus syntax and wiring; no installer launched.'
} finally {
    Remove-Item -LiteralPath $root -Recurse -Force
}
