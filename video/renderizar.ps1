$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath (Split-Path -Path $PSScriptRoot -Parent)
$env:PYTHONUTF8='1'
powershell.exe -NoProfile -File video/locucao.ps1
if ($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
manim render --media_dir video/media --disable_caching -r 1920,1080 --fps 24 --verbosity WARNING --progress_bar none video/fonte.py Fonte
if ($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
$arquivo=(Get-ChildItem video/media -Recurse -Filter 'Fonte.mp4' | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
ffmpeg -y -hide_banner -loglevel error -i "$arquivo" -i "video/temporarios/voz.wav" -i "video/Fonte_UDR.srt" -map 0:v -map 1:a -map 2:0 -c:s mov_text -metadata:s:s:0 language=por -metadata:s:a:0 language=por -c:v copy -c:a aac -b:a 128k -movflags +faststart -metadata title="A fonte do UniFi Dream Router" video/Fonte_UDR.mp4
if ($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact video/Fonte_UDR.mp4
