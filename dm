#!/usr/bin/env bash
# Atalhos para o projeto no Linux. Prioriza as ferramentas instaladas na pasta local.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
export PATH="$PWD/.local/bin:$PWD/.venv/bin:$PATH"

case ${1:-ajuda} in
  mapa) exec xdg-open "$PWD/index.html" ;;
  3d) exec xdg-open "$PWD/Fonte-UDR-3D.html" ;;
  laboratorio) exec xdg-open "$PWD/simulacoes/laboratorio.html" ;;
  esquema) exec eeschema "$PWD/esquema/Fonte_DM.kicad_sch" ;;
  placa) exec pcbnew "$PWD/kicad/Mapa_DM.kicad_pcb" ;;
  simular) exec ltspice "$PWD/simulacoes/conjunto.cir" ;;
  ensaios|variacoes)
    runner=plugins/kicad-happy/skills/spice/scripts/run_external_deck.py
    for modelo in entrada elevador sincrono conjunto; do
      python3 "$runner" --simulator ltspice --timeout 150 "simulacoes/$modelo.cir"
      grep ' FROM .* TO ' "simulacoes/$modelo.log"
    done
    python3 simulacoes/curvas.py
    if [[ $1 == variacoes ]]; then python3 simulacoes/variacoes.py; fi
    ;;
  gerar)
    python3 kicad/gerar_mapa.py
    python3 fotos/sincronizar.py
    python3 esquema/gerar_esquema.py
    kicad-cli sch export pdf --exclude-drawing-sheet -o esquema/Fonte_DM.pdf esquema/Fonte_DM.kicad_sch
    python3 visualizador/gerar.py
    ;;
  video)
    # Reutiliza as oito falas em WAV gravadas no projeto.
    destino="$PWD/.local/video"
    mkdir -p "$destino"
    manim render --media_dir "$destino" --disable_caching -r 1920,1080 --fps 24 \
      --verbosity WARNING --progress_bar none video/fonte.py Fonte
    ffmpeg -y -hide_banner -loglevel error -i "$destino/videos/fonte/1080p24/Fonte.mp4" \
      -i video/temporarios/voz.wav -i video/Fonte_UDR.srt -map 0:v -map 1:a -map 2:0 \
      -c:s mov_text -metadata:s:s:0 language=por -metadata:s:a:0 language=por \
      -c:v copy -c:a aac -b:a 128k -movflags +faststart \
      -metadata title="A fonte do UniFi Dream Router" "$destino/Fonte_UDR.mp4"
    ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact "$destino/Fonte_UDR.mp4"
    ;;
  ajuda|-h|--help)
    cat <<'HELP'
Use ./dm seguido do comando desejado.

  mapa          Abrir o mapa fotográfico
  3d            Abrir o visualizador portátil
  laboratorio   Abrir o laboratório no navegador
  esquema       Editar o esquema no KiCad
  placa         Editar a placa no KiCad (Alt + 3 para a vista 3D)
  simular       Abrir conjunto.cir no LTspice
  ensaios       Rodar os quatro modelos e atualizar curvas.json
  variacoes     Rodar os ensaios e atualizar os 13 cenários do laboratório
  gerar         Recriar os arquivos KiCad, o PDF, o inventário e os mapas HTML e SVG
  video         Renderizar .local/video/Fonte_UDR.mp4 com a locução existente
HELP
    ;;
  *) echo "Comando desconhecido. Consulte ./dm ajuda." >&2; exit 2 ;;
esac
