#!/usr/bin/env bash
# Atalhos para o projeto no Linux. Prioriza as ferramentas instaladas na pasta local.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
export PATH="$PWD/.local/bin:$PWD/.venv/bin:$PATH"

# Git não transporta pastas vazias. Recrie a caixa também em clones novos.
mkdir -p -- _InBOX
case ${1:-ajuda} in
  inbox) shift; exec python3 fotos/entrada.py "$@" ;;
  downloads) shift; exec python3 revisao09/downloads.py "$@" ;;
  caixa) exec xdg-open "$PWD/_InBOX" ;;
  resultados) mkdir -p resultados; exec xdg-open "$PWD/resultados" ;;
  mapa) exec xdg-open "$PWD/index.html" ;;
  documentario)
    pasta="$PWD/resultados/UDR_20min"
    pagina="https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/filme-20min"
    shift
    case "${1:-}" in
      "") arq=UDR_20min_Multilingue.mp4 ;;
      --pt) arq=UDR_YouTube_pt-BR.mp4 ;;
      --en) arq=UDR_YouTube_en.mp4 ;;
      --sala) arq=UDR_Assistir.html ;;
      --previa) arq=UDR_Abertura_pt-BR.mp4 ;;
      --short) arq=UDR_Short_pt-BR.mp4 ;;
      --kit) arq=UDR_Kit_YouTube.zip ;;
      --pasta) arq="" ;;
      --downloads) exec xdg-open "$pagina" ;;
      --verificar) exec python3 documentario/pacote.py "$@" ;;
      --auditar) exec python3 documentario/verificar.py --completo ;;
      --montar|--retomar) exec ./documentario/montar.sh "$@" ;;
      *) echo "Consulte ./dm ajuda e documentario/README.md" >&2; exit 2 ;;
    esac
    if [[ -r "$pasta/$arq" ]]; then exec xdg-open "$pasta/$arq"; fi
    exec xdg-open "$pagina"
    ;;
  fotogrametria)
    export OPENBLAS_NUM_THREADS=1
    pasta=revisao10/fotogrametria
    shift
    case ${1:-} in
      --calibrar) shift; exec python3 "$pasta/calibrar.py" "$@" ;;
      --conferir)
        python3 "$pasta/medir.py" --conferir
        exec python3 "$pasta/nuvem.py" --conferir
        ;;
      --medir) shift; exec python3 "$pasta/medir.py" "$@" ;;
      --nuvem) shift; exec python3 "$pasta/nuvem.py" "$@" ;;
      "") exec xdg-open "$PWD/revisao10/fotogrametria/medidas.csv" ;;
      *) echo "Use ./dm fotogrametria [--calibrar|--medir|--nuvem|--conferir]" >&2; exit 2 ;;
    esac
    ;;
  faces)
    pasta=revisao09/analise/faces
    case ${2:-} in
      "") exec xdg-open "$PWD/revisao09/analise/Frente_e_verso.html" ;;
      --gerar)
        python3 "$pasta/medir.py"
        python3 "$pasta/variacao.py"
        python3 "$pasta/gerar.py"
        exec python3 "$pasta/validar.py" --previa
        ;;
      --conferir)
        python3 "$pasta/variacao.py" --conferir
        python3 "$pasta/gerar.py" --conferir
        exec python3 "$pasta/validar.py"
        ;;
      *) echo "Use ./dm faces [--gerar|--conferir]" >&2; exit 2 ;;
    esac
    ;;
  3d) exec xdg-open "$PWD/revisao09/3d/Inspecao_UDR.html" ;;
  3d07) exec xdg-open "$PWD/Fonte-UDR-3D.html" ;;
  inspecao) exec python3 revisao09/inspecao/gerar.py ;;
  mecanica) exec freecad "$PWD/revisao09/3d/Placa_UDR_09.step" ;;
  step) shift; exec python3 revisao09/modelo/mecanica.py "$@" ;;
  retorno) shift; exec python3 revisao09/simulacao/retorno/ensaiar.py "$@" ;;
  micro) shift; exec python3 revisao09/simulacao/microscopia/ensaiar.py "$@" ;;
  fabricante) shift; exec python3 revisao09/simulacao/fabricante/ensaiar.py "$@" ;;
  dados-spice) exec python3 revisao09/simulacao/pacote.py ;;
  laboratorio) exec xdg-open "$PWD/simulacoes/laboratorio.html" ;;
  esquema) exec eeschema "$PWD/revisao09/kicad/UDR_09.kicad_sch" ;;
  placa)
    case ${2:-} in
      "") exec pcbnew "$PWD/revisao09/kicad/UDR_09.kicad_pcb" ;;
      --comparacao) exec pcbnew "$PWD/revisao09/kicad/UDR_09_Comparacao.kicad_pcb" ;;
      *) echo "Use ./dm placa [--comparacao]" >&2; exit 2 ;;
    esac
    ;;
  simular) exec ltspice "$PWD/revisao09/simulacao/Fonte_LTspice.cir" ;;
  modelo)
    app=${BLENDER:-blender}
    if [[ -z ${BLENDER:-} && -x /snap/blender/current/blender ]]; then app=/snap/blender/current/blender; fi
    exec "$app" "$PWD/revisao09/3d/UDR_09.blend"
    ;;
  conferir) exec ./revisao09/cad.sh conferir ;;
  cad) shift; exec ./revisao09/cad.sh "$@" ;;
  bancada)
    shift
    python3 revisao09/simulacao/ensaios.py "$@"
    exec python3 revisao09/simulacao/graficos.py
    ;;
  esquema07) exec eeschema "$PWD/esquema/Fonte_DM.kicad_sch" ;;
  placa07) exec pcbnew "$PWD/kicad/Mapa_DM.kicad_pcb" ;;
  simular07) exec ltspice "$PWD/simulacoes/conjunto.cir" ;;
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
  assistir)
    case "${2:-}" in
      "") arq=Por_dentro_da_fonte.mp4 ;;
      --legendado) arq=Por_dentro_da_fonte_legendado.mp4 ;;
      --previa) arq=Previa_45s.mp4 ;;
      *) echo "Use ./dm assistir [--legendado|--previa]" >&2; exit 2 ;;
    esac
    if [[ -r resultados/$arq ]]; then
      exec xdg-open "$PWD/resultados/$arq"
    fi
    exec xdg-open "https://github.com/tarikdsm/Placa_potencia_DM/releases/tag/placa-09"
    ;;
  filme) shift; exec ./revisao09/filme/entrega.sh "$@" ;;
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

  inbox         Processar _InBOX e listar materiais por analisar (--listar só consulta)
  caixa         Abrir _InBOX no gerenciador de arquivos
  downloads     Conferir os arquivos da publicação por SHA-256 (--todos exige o lote completo)
  resultados    Abrir os vídeos e os pacotes disponíveis localmente
  mapa          Abrir o mapa fotográfico
  fotogrametria Abrir a tabela de medidas (--conferir, --calibrar, --medir ou --nuvem)
  faces         Comparar fotos alinhadas das duas faces (--gerar ou --conferir)
  3d            Abrir a montagem, as trilhas e as curvas da R09 no navegador
  3d07          Abrir o visualizador portátil anterior e seu caderno
  inspecao      Gerar o HTML de inspeção da revisão 09
  mecanica      Abrir o arquivo STEP da montagem no FreeCAD
  step          Gerar o STEP (--conferir só verifica, --pacote inclui um ZIP)
  dados-spice   Reunir as curvas brutas em ZIP depois de bancada --lt
  retorno       Simular o fio preto, D6, D11 e a comutação de XQ1
  micro         Simular C23, XC5 e o provável HCI70R600 (--conferir ou --pacote)
  fabricante    Ensaiar os modelos da TI (--instalar para a primeira execução)
  laboratorio   Abrir o laboratório no navegador
  esquema       Editar o esquema no KiCad
  placa         Editar a placa no KiCad (Alt + 3 para a vista 3D)
  placa --comparacao  Abrir a variante óptica de G_PRI e CS_PRI no KiCad
  modelo        Abrir a montagem editável no Blender
  simular       Abrir Fonte_LTspice.cir no LTspice
  conferir      Conferir a paridade do esquema, o DRC, o ERC e o GLB
  cad           Recriar CAD e GLB da revisão 09 (cad estudio inclui Blender)
  bancada       Simular a revisão 09 no ngspice (--lt também compara o LTspice)
  esquema07, placa07 e simular07 abrem os arquivos anteriores
  ensaios       Rodar os quatro modelos e atualizar curvas.json
  variacoes     Rodar os ensaios e atualizar os 13 cenários do laboratório
  gerar         Recriar os arquivos KiCad, o PDF, o inventário e os mapas HTML e SVG
  documentario  Ver o filme de 20 min (--sala, --pt, --en, --previa ou --short)
  documentario --kit     Abrir o kit do YouTube (--pasta ou --downloads para todos os arquivos)
  documentario --verificar [pasta] [--todos]   Conferir o SHA-256 dos arquivos baixados
  documentario --auditar    Decodificar os dois cortes e validar as faixas e os tempos
  documentario --montar     Renderizar o documentário (--retomar aproveita capítulos prontos)
  assistir      Abrir o filme da R09 (--legendado ou --previa) ou acessar os downloads
  filme         Montar as duas versões do filme (--verificar confere os MP4)
  filme --previa  Renderizar a prévia legendada de 45 s
  video         Renderizar .local/video/Fonte_UDR.mp4 com a locução existente
HELP
    ;;
  *) echo "Comando desconhecido. Consulte ./dm ajuda." >&2; exit 2 ;;
esac
