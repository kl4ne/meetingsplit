$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Set-Location -LiteralPath $PSScriptRoot
$root = (Resolve-Path -LiteralPath $PSScriptRoot).Path
# Fail closed unless this is the exact, complete package.
$checksumFile = Join-Path $root 'SHA256SUMS.txt'
if (!(Test-Path -LiteralPath $checksumFile -PathType Leaf)) { throw 'Falta SHA256SUMS.txt. Extrae el ZIP completo en una carpeta nueva.' }
$expectedFiles = @{}
foreach ($line in [IO.File]::ReadAllLines($checksumFile)) {
    if ($line -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'SHA256SUMS.txt tiene formato inválido.' }
    $hash = $Matches[1]
    $relative = $Matches[2].Replace('/','\')
    if ([IO.Path]::IsPathRooted($relative) -or $relative -match '(^|\\)\.\.(\\|$)') { throw 'Ruta no permitida en SHA256SUMS.txt.' }
    $full = [IO.Path]::GetFullPath((Join-Path $root $relative))
    if (!$full.StartsWith($root + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) { throw 'Ruta fuera del paquete.' }
    if (!(Test-Path -LiteralPath $full -PathType Leaf)) { throw ('Falta archivo: ' + $relative) }
    if ((Get-FileHash -LiteralPath $full -Algorithm SHA256).Hash.ToLowerInvariant() -ne $hash) { throw ('Hash incorrecto: ' + $relative) }
    $expectedFiles[$relative] = $true
}
$actualFiles = @(Get-ChildItem -LiteralPath $root -File -Recurse | Where-Object { $_.FullName -ne $checksumFile })
if ($actualFiles.Count -ne $expectedFiles.Count) { throw 'La carpeta contiene archivos faltantes o adicionales. Extrae el ZIP completo en una carpeta nueva.' }
foreach ($file in $actualFiles) {
    $relative = $file.FullName.Substring($root.Length + 1).Replace('\','/')
    if (!$expectedFiles.ContainsKey($relative.Replace('/','\'))) { throw ('Archivo adicional: ' + $relative) }
}
$record = Join-Path $root 'firewall-qa-id.txt'
$helper = Join-Path $root 'Firewall_QA.ps1'
$helperProcess = $null
$donePath = $null
$requestPath = $null
try {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    if ($principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) { throw 'Ejecuta el CMD normalmente, no como administrador.' }

    Add-Type -AssemblyName System.Windows.Forms
    $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
    $dialog.Description = 'Selecciona la carpeta modelo-community1 que ya descargaste.'
    $dialog.ShowNewFolderButton = $false
    $knownModel = Join-Path $env:USERPROFILE 'Downloads\MeetingSplit_Preparar_Community1\modelo-community1'
    if (Test-Path -LiteralPath (Join-Path $knownModel 'config.yaml')) { $dialog.SelectedPath = $knownModel }
    else { $dialog.SelectedPath = $env:USERPROFILE }
    if ($dialog.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { throw 'Selección cancelada.' }
    $model = $dialog.SelectedPath
    if (!(Test-Path -LiteralPath (Join-Path $model 'config.yaml') -PathType Leaf)) { throw 'Selecciona la carpeta modelo-community1 que contiene config.yaml.' }

    Write-Host 'Buscando el entorno Python 3.13 ya instalado...'
    $candidates = New-Object System.Collections.Generic.List[string]
    $localExe = Join-Path $root 'qa-runtime\Scripts\python.exe'
    if (Test-Path -LiteralPath $localExe) { $candidates.Add($localExe) }
    $downloads = Join-Path $env:USERPROFILE 'Downloads'
    if (Test-Path -LiteralPath $downloads) {
        foreach ($folder in @(Get-ChildItem -LiteralPath $downloads -Directory -Filter 'MeetingSplit_Prueba_Community1*' -ErrorAction SilentlyContinue)) {
            $candidate = Join-Path $folder.FullName 'qa-runtime\Scripts\python.exe'
            if ((Test-Path -LiteralPath $candidate) -and !$candidates.Contains($candidate)) { $candidates.Add($candidate) }
        }
    }
    $pythonExe = $null
    foreach ($candidate in $candidates) {
        & $candidate -c "import struct,sys,importlib.metadata as m,torch; assert sys.version_info[:2]==(3,13) and struct.calcsize('P')==8; assert m.version('pyannote.audio')=='4.1.1'; assert str(torch.__version__)=='2.15.0+cpu'"
        if ($LASTEXITCODE -eq 0) { $pythonExe = $candidate; break }
    }
    if (!$pythonExe) {
        & py -3.13 -c "import struct,sys; assert sys.version_info[:2]==(3,13) and struct.calcsize('P')==8"
        if ($LASTEXITCODE -ne 0) { throw 'Se requiere Python 3.13 de 64 bits.' }
        $venv = Join-Path $root 'qa-runtime'
        if (Test-Path -LiteralPath $venv) { $venv = Join-Path $root ('qa-runtime-' + (Get-Date -Format 'yyyyMMdd-HHmmss')) }
        & py -3.13 -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno Python.' }
        $pythonExe = Join-Path $venv 'Scripts\python.exe'
        & $pythonExe -m pip --disable-pip-version-check install --require-hashes --no-deps --only-binary=:all: -r (Join-Path $root 'speaker-lock.txt')
        if ($LASTEXITCODE -ne 0) { throw 'Falló la instalación de dependencias fijadas.' }
    }
    & $pythonExe -m pip check
    if ($LASTEXITCODE -ne 0) { throw 'Las dependencias no pasan pip check.' }
    $baseExe = (& $pythonExe -c "import sys; print(sys._base_executable)" | Select-Object -Last 1).Trim()
    if ($LASTEXITCODE -ne 0 -or !(Test-Path -LiteralPath $baseExe -PathType Leaf)) { throw 'No se encontró Python base.' }

    Write-Host 'Verificando paquete, módulos locales, modelo y referencia...'
    & $pythonExe -m qa.verify_trial --package-root $root --model-dir $model
    if ($LASTEXITCODE -ne 0) { throw 'Falló la verificación previa. No se inició la inferencia.' }

    $resultName = 'resultado-community1.json'
    if (Test-Path -LiteralPath (Join-Path $root $resultName)) { $resultName = 'resultado-community1-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.json' }
    $resultPath = Join-Path $root $resultName
    $prefix = 'MeetingSplit-Community1-QA-' + [guid]::NewGuid().ToString('N')
    $requestPath = Join-Path $root 'firewall-qa-request.json'
    $readyPath = Join-Path $root 'firewall-qa-ready.txt'
    $donePath = Join-Path $root 'firewall-qa-done.txt'
    $cleanPath = Join-Path $root 'firewall-qa-clean.txt'
    $errorPath = Join-Path $root 'firewall-qa-error.txt'
    foreach ($path in @($readyPath,$donePath,$cleanPath,$errorPath)) { if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path -Force } }
    @{
        rule_prefix=$prefix; python_exe=$pythonExe; base_exe=$baseExe; record_path=$record
        ready_path=$readyPath; done_path=$donePath; clean_path=$cleanPath; error_path=$errorPath
        timeout_seconds=2100
    } | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $requestPath -Encoding UTF8

    Write-Host 'Windows mostrará UNA solicitud UAC para bloquear temporalmente la salida de Python.'
    Write-Host 'Pulsa Sí. La inferencia se ejecuta con tu usuario normal, nunca como administrador.'
    $helperArgs = '-NoProfile -ExecutionPolicy Bypass -File "' + $helper + '" -Action AddAndWait -RequestPath "' + $requestPath + '"'
    $helperProcess = Start-Process -FilePath "$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe" -ArgumentList $helperArgs -Verb RunAs -WindowStyle Hidden -PassThru
    $deadline = (Get-Date).AddSeconds(60)
    while (!(Test-Path -LiteralPath $readyPath) -and (Get-Date) -lt $deadline) {
        if ($helperProcess.HasExited) { break }
        Start-Sleep -Milliseconds 300
    }
    if (!(Test-Path -LiteralPath $readyPath)) {
        if (Test-Path -LiteralPath $errorPath) { throw (Get-Content -Raw -LiteralPath $errorPath) }
        throw 'No se activó el bloqueo. Si cancelaste UAC, vuelve a ejecutar el mismo CMD y pulsa Sí.'
    }

    $env:PYANNOTE_METRICS_ENABLED='0'; $env:HF_HUB_OFFLINE='1'; $env:HF_HUB_DISABLE_TELEMETRY='1'
    $env:TRANSFORMERS_OFFLINE='1'; $env:HF_DATASETS_OFFLINE='1'; $env:WANDB_DISABLED='true'; $env:DO_NOT_TRACK='1'
    Remove-Item Env:HF_TOKEN,Env:HUGGING_FACE_HUB_TOKEN -ErrorAction SilentlyContinue
    $stdout = Join-Path $root 'resultado-community1.stdout.log'
    $stderr = Join-Path $root 'resultado-community1.stderr.log'
    $args = @('-m','qa.community1_local_trial','--model-dir',('"' + $model + '"'),
        '--model-manifest',('"' + (Join-Path $root 'model-manifest.json') + '"'),
        '--model-manifest-sha',(Get-FileHash (Join-Path $root 'model-manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant(),
        '--audio',('"' + (Join-Path $root 'fixture.wav') + '"'),
        '--audio-sha','066e031a6c7060808771c2f12d2a7851c1550e81a5e956aa3cdcec1a769e7656',
        '--reference',('"' + (Join-Path $root 'reference.json') + '"'),
        '--reference-sha','52ec2c24d3ba67c0d82669156244c914f7c740c002060b6792971eca08590a11',
        '--output',('"' + $resultPath + '"'),'--independent-qa-fixture')
    Write-Host 'Ejecutando una sola evaluación CPU de 120 segundos. Puede tardar; no cierres la ventana.'
    $process = Start-Process -FilePath $pythonExe -ArgumentList ($args -join ' ') -WorkingDirectory $root -NoNewWindow -PassThru -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    if (!$process.WaitForExit(1800000)) { $process.Kill(); $process.WaitForExit(); throw 'La inferencia superó 30 minutos.' }
    if (Test-Path -LiteralPath $stdout) { Get-Content $stdout | ForEach-Object { Write-Host $_ } }
    if (Test-Path -LiteralPath $stderr) { Get-Content $stderr | ForEach-Object { Write-Host $_ -ForegroundColor DarkYellow } }
    if ($process.ExitCode -ne 0) { throw ('Inferencia terminó con código ' + $process.ExitCode + '. Revisa el log stderr.') }
    if (!(Test-Path -LiteralPath $resultPath -PathType Leaf)) { throw 'No se generó el JSON de resultados.' }
    Write-Host ('PRUEBA COMPLETADA: ' + $resultPath) -ForegroundColor Green
} catch {
    Write-Host ('ERROR: ' + $_.Exception.Message) -ForegroundColor Red
    if (Test-Path -LiteralPath $record) { Write-Host 'Quedan reglas QA registradas. Ejecuta Restaurar_Red_QA.cmd si no se retiraron automáticamente.' }
    else { Write-Host 'No quedan reglas QA registradas.' }
} finally {
    if ($donePath) { try { Set-Content -LiteralPath $donePath -Value 'DONE' -Encoding ascii } catch {} }
    if ($helperProcess -and !$helperProcess.HasExited) { [void]$helperProcess.WaitForExit(45000) }
    if ($donePath -and (Test-Path -LiteralPath (Join-Path $root 'firewall-qa-clean.txt'))) {
        Write-Host 'Reglas temporales retiradas automáticamente.' -ForegroundColor Green
    }
    foreach ($path in @($requestPath,(Join-Path $root 'firewall-qa-ready.txt'),$donePath,(Join-Path $root 'firewall-qa-clean.txt'),(Join-Path $root 'firewall-qa-error.txt'))) {
        if ($path -and (Test-Path -LiteralPath $path)) { Remove-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue }
    }
}
