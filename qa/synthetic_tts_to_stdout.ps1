$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Speech

$stream = New-Object System.IO.MemoryStream
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer

try {
    $voice = $synth.GetInstalledVoices() |
        Where-Object { $_.Enabled -and $_.VoiceInfo.Culture.Name.StartsWith('en') } |
        Select-Object -First 1

    if ($null -eq $voice) {
        throw 'No enabled English System.Speech voice is installed on this runner.'
    }

    $synth.SelectVoice($voice.VoiceInfo.Name)
    $synth.Rate = 0
    $synth.Volume = 100
    $synth.SetOutputToWaveStream($stream)
    $synth.Speak('This is a meeting test. The meeting starts at ten. Please review the audio pipeline.')
    $synth.SetOutputToNull()

    $bytes = $stream.ToArray()
    if ($bytes.Length -lt 44) {
        throw 'System.Speech returned an empty WAV stream.'
    }

    [Console]::Error.WriteLine('VOICE_NAME=' + $voice.VoiceInfo.Name)
    [Console]::Error.WriteLine('VOICE_CULTURE=' + $voice.VoiceInfo.Culture.Name)
    [Console]::OpenStandardOutput().Write($bytes, 0, $bytes.Length)
}
finally {
    $synth.Dispose()
    $stream.Dispose()
}
