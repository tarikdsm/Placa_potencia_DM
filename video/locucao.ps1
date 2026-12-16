$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$dir = Join-Path $PSScriptRoot 'temporarios'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$falas = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'falas.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$voz = New-Object System.Speech.Synthesis.SpeechSynthesizer
try {
    $voz.SelectVoice('Microsoft Maria Desktop')
    $voz.Rate = 1
    for ($i=0; $i -lt $falas.Count; $i++) {
        $voz.SetOutputToWaveFile((Join-Path $dir ("fala-{0}.wav" -f $i)))
        $voz.Speak($falas[$i][1])
        $voz.SetOutputToNull()
    }
} finally { $voz.Dispose() }
