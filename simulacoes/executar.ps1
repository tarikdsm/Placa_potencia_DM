param([switch]$Variacoes)
$ErrorActionPreference = "Stop"
$root = Split-Path -Path $PSScriptRoot -Parent
$python = Join-Path $root '.venv\Scripts\python.exe'
$runner = Join-Path $root 'plugins\kicad-happy\skills\spice\scripts\run_external_deck.py'
foreach ($name in @('entrada','elevador','sincrono','conjunto')) {
    $file = Join-Path $PSScriptRoot "$name.cir"
    & $python -B -X utf8 $runner --simulator ltspice --timeout 150 $file
    if ($LASTEXITCODE -ne 0) {throw "Erro no LTspice em $name"}
    $measures = Select-String -Path (Join-Path $PSScriptRoot "$name.log") -Pattern ' FROM .* TO '
    if (-not $measures) {throw "Medidas ausentes em $name"}
    $measures | ForEach-Object {Write-Output $_.Line}
}
& $python -B -X utf8 (Join-Path $PSScriptRoot 'curvas.py')
if ($LASTEXITCODE -ne 0) {throw 'Falha ao exportar curvas do video.'}
if ($Variacoes) {
    & $python -B -X utf8 (Join-Path $PSScriptRoot 'variacoes.py')
    if ($LASTEXITCODE -ne 0) {throw 'Falha ao atualizar o laboratorio.'}
}
