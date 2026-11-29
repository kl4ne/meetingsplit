# Run ONLY on an ephemeral GitHub Windows runner. Never overwrite a user's app.
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true') { throw 'Installer smoke test is restricted to disposable CI runners.' }
$repoTask = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
. (Join-Path $PSScriptRoot 'windows_package_version.ps1')
$versionTask = Get-MeetingSplitPackageVersion (Join-Path $repoTask 'desktop\version.py')
$setupTask = Join-Path $repoTask "dist\MeetingSplit_Setup_v$versionTask.exe"
$portableTask = Join-Path $repoTask 'dist\MeetingSplit'
$qaRootTask = Join-Path $repoTask 'work\installer-smoke'
$installTask = Join-Path $qaRootTask 'app'
$dataTask = Join-Path $qaRootTask 'data'
New-Item -ItemType Directory -Force $qaRootTask,$dataTask | Out-Null
Set-Content -LiteralPath (Join-Path $dataTask 'preserve.txt') -Value 'Synthetic data must survive uninstall.'

function Invoke-BoundedInstallerTask([string]$stageTask, [string]$exeTask, [string[]]$argsTask) {
    Write-Output "Starting installer QA stage: $stageTask"
    $processTask = Start-Process -FilePath $exeTask -ArgumentList $argsTask -WorkingDirectory (Split-Path -LiteralPath $exeTask) -PassThru -WindowStyle Hidden
    if (-not $processTask.WaitForExit(180000)) {
        Stop-Process -Id $processTask.Id -Force
        throw "Installer QA stage ${stageTask} timed out in 180 seconds."
    }
    if ($processTask.ExitCode -ne 0) { throw "Installer QA stage ${stageTask} exited with $($processTask.ExitCode)" }
}

function Confirm-InstalledPayloadTask {
    $filesTask = @(Get-ChildItem -LiteralPath $portableTask -Recurse -File)
    if (!$filesTask.Count) { throw 'No frozen portable payload to compare.' }
    foreach ($fileTask in $filesTask) {
        $relativeTask = [IO.Path]::GetRelativePath($portableTask,$fileTask.FullName)
        $installedTask = Join-Path $installTask $relativeTask
        if (!(Test-Path -LiteralPath $installedTask -PathType Leaf) -or
            (Get-FileHash -LiteralPath $fileTask.FullName -Algorithm SHA256).Hash -ne
            (Get-FileHash -LiteralPath $installedTask -Algorithm SHA256).Hash) {
            throw "Installed payload differs: $relativeTask"
        }
    }
}

$argsTask = @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/NOICONS','/TASKS=""',
    ('/DIR="'+$installTask+'"'),('/LOG="'+(Join-Path $qaRootTask 'install.log')+'"'))
Invoke-BoundedInstallerTask 'clean-install' $setupTask $argsTask
Confirm-InstalledPayloadTask
$exeTask = Join-Path $installTask 'MeetingSplit.exe'
if (-not (Test-Path -LiteralPath $exeTask)) { throw 'Clean install did not create the app.' }
if (-not (Test-Path -LiteralPath (Join-Path $installTask '_internal\docs\OPTIONAL_COMPONENTS.md'))) { throw 'Component/license notices missing.' }
Invoke-BoundedInstallerTask 'self-check' $exeTask @('--self-check',('"'+(Join-Path $qaRootTask 'frozen-check.json')+'"'))
$checkTask = Get-Content -LiteralPath (Join-Path $qaRootTask 'frozen-check.json') -Raw | ConvertFrom-Json
if ($checkTask.version -ne $versionTask) { throw 'Wrong installed version.' }
if (-not $checkTask.packaged) { throw 'Self-check did not run from frozen application.' }
$env:QT_QPA_PLATFORM = 'offscreen'
$env:QTWEBENGINE_CHROMIUM_FLAGS = '--disable-gpu'
$uiReportTask = Join-Path $qaRootTask 'frozen-ui-check.json'
Invoke-BoundedInstallerTask 'webengine-paint-and-teardown' $exeTask @('--ui-qa',('"'+$uiReportTask+'"'))
$uiCheckTask = Get-Content -LiteralPath $uiReportTask -Raw | ConvertFrom-Json
if (-not $uiCheckTask.ok -or -not $uiCheckTask.teardown_complete) { throw 'Frozen WebEngine did not render the existing five-screen UI.' }

# Upgrade/reinstall over the test installation; no real user installation exists.
Invoke-BoundedInstallerTask 'same-version-reinstall' $setupTask $argsTask
Confirm-InstalledPayloadTask
if (-not (Test-Path -LiteralPath $exeTask)) { throw 'Reinstall lost the app.' }
Invoke-BoundedInstallerTask 'uninstall' (Join-Path $installTask 'unins000.exe') @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART')
if (Test-Path -LiteralPath $exeTask) { throw 'Uninstall did not remove the executable.' }
if (-not (Test-Path -LiteralPath (Join-Path $dataTask 'preserve.txt'))) { throw 'Uninstall removed data outside app folder.' }

@{
    clean_install = $true; same_version_reinstall = $true; uninstall = $true
    external_data_preserved = $true; installed_payload_matches_portable = $true; frozen_self_check = $checkTask; frozen_ui = $uiCheckTask
    not_tested = @('interactive cancellation','upgrade from user-installed 0.8.5',
        'optional runtime network installation','GPU inference on runner','SmartScreen/signing')
} | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath (Join-Path $qaRootTask 'installer-qa.json') -Encoding UTF8
Write-Output 'Disposable Windows installer smoke checks passed.'
