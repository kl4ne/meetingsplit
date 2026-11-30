# QA-only pinned LGPL FFmpeg executables for tests; never packages binaries.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
Set-Location $root
$assetUrl = 'https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/download/autobuild-2026-11-24-12-41/ffmpeg-n8.1.3-41-ga8029b6528-win64-lgpl-shared-8.1.zip'
$expectedHash = 'dbed3e64d68de76472bf2cd0b0f3250384fb96bac14b635a708e998f6e1d6996'
$expectedBytes = 81544256
$tempRoot = Join-Path $env:RUNNER_TEMP 'MeetingSplit-FFmpeg-QA'
$archive = Join-Path $tempRoot 'ffmpeg-lgpl.zip'
$extract = Join-Path $tempRoot 'extract'
New-Item -ItemType Directory -Force $tempRoot | Out-Null
try {
  Invoke-WebRequest -Uri $assetUrl -OutFile $archive -MaximumRedirection 8
  $actualHash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
  if ($actualHash -ne $expectedHash) { throw "Pinned LGPL FFmpeg digest mismatch: $actualHash" }
  if ((Get-Item -LiteralPath $archive).Length -ne $expectedBytes) { throw 'Pinned LGPL FFmpeg size mismatch' }
  Expand-Archive -LiteralPath $archive -DestinationPath $extract -Force
  $found = @(Get-ChildItem -Path $extract -Recurse -File -Filter ffmpeg.exe)
  if ($found.Count -ne 1) { throw "Expected exactly one ffmpeg.exe, found $($found.Count)" }
  $binaryDir = $found[0].Directory.FullName
  foreach ($name in @('ffprobe.exe')) {
    if (!(Test-Path -LiteralPath (Join-Path $binaryDir $name) -PathType Leaf)) { throw "Pinned LGPL media tool missing: $name" }
  }
  $dlls = @(Get-ChildItem -LiteralPath $binaryDir -File -Filter '*.dll')
  if (!$dlls.Count) { throw 'Pinned LGPL FFmpeg runtime DLLs missing' }
  if ($dlls.Name -match '(?i)x264|x265|xvid') { throw 'Unexpected GPL codec DLL in test media tools' }
  $bin = Join-Path $root 'bin'
  New-Item -ItemType Directory -Force $bin | Out-Null
  foreach ($name in @('ffmpeg.exe','ffprobe.exe')) {
    Copy-Item -LiteralPath (Join-Path $binaryDir $name) -Destination (Join-Path $bin $name) -Force
  }
  Copy-Item -LiteralPath (Join-Path $binaryDir '*.dll') -Destination $bin -Force
  foreach ($name in @('ffmpeg.exe','ffprobe.exe')) {
    $output = & (Join-Path $bin $name) -version 2>&1
    if ($LASTEXITCODE -ne 0) { throw "$name failed to start" }
    $configuration = ($output | Where-Object { $_ -match '^\s*configuration:' }) -join ' '
    if (!$configuration) { throw "$name omitted build configuration" }
    if ($configuration -match '--enable-(gpl|nonfree|libx264|libx265|libxvid)(\s|$)') {
      throw "$name reports a GPL/nonfree build configuration"
    }
    Write-Output ($output | Select-Object -First 1)
  }
  Write-Output "Pinned LGPL FFmpeg test tools ready; archive SHA-256 $actualHash. Not a packaged application binary."
} finally {
  Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
}
