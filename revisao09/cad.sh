#!/usr/bin/env bash
# Recria os produtos do modelo. Execute a partir de qualquer diretório.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
export PATH="$PWD/.local/bin:$PWD/.venv/bin:$PATH"
dir=revisao09/modelo
tmp=.local/r09
kicad=revisao09/kicad/UDR_09
mkdir -p "$tmp"
if [[ ${1:-} != conferir ]]; then
    python3 "$dir/placa.py"
    python3 "$dir/folhas.py"
    python3 "$dir/trilhas.py"
    python3 "$dir/pcb.py"
    kicad-cli sch export pdf --exclude-drawing-sheet --exclude-pdf-property-popups \
        --exclude-pdf-hierarchical-links --no-background-color --draw-hop-over \
        -o "$kicad.pdf" "$kicad.kicad_sch"
    python3 "$dir/recortar.py"
    kicad-cli pcb drc --refill-zones --save-board --exit-code-violations --format json \
        --schematic-parity -o "$tmp/preenchimento.json" "$kicad.kicad_pcb"
    python3 "$dir/exportar.py"
fi
kicad-cli sch export netlist --format kicadxml -o "$tmp/pinos.xml" "$kicad.kicad_sch"
kicad-cli sch erc --format json --exit-code-violations -o "$tmp/erc.json" "$kicad.kicad_sch"
kicad-cli pcb drc --format json --schematic-parity --exit-code-violations \
    -o "$tmp/drc.json" "$kicad.kicad_pcb"
python3 "$dir/conferir.py" "$tmp/pinos.xml"
python3 "$dir/verificar3d.py"
if [[ ${1:-} == estudio ]]; then
    app=${BLENDER:-blender}
    if [[ -z ${BLENDER:-} && -x /snap/blender/current/blender ]]; then app=/snap/blender/current/blender; fi
    "$app" -b -t 12 --python-exit-code 2 -P "$dir/estudio.py" -- --imagens
    python3 "$dir/metadados.py"
fi
