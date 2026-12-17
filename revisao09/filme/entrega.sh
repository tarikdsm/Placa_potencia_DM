#!/usr/bin/env bash
# Montagem local do vídeo. Nenhum comando desta rotina publica em serviços externos.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/../.."
export PATH="$PWD/.local/bin:$PWD/.venv/bin:$PATH"
dir=revisao09/filme
case "${1:-}" in
    --verificar) exec python3 "$dir/publicar.py" --verificar ;;
    --retomar|--previa) op=() ;;
    "") op=(--forcar) ;;
    *) echo "Uso: ./dm filme [--retomar|--verificar|--previa]" >&2;exit 1 ;;
esac
python3 "$dir/preparar.py"
# As malhas intermediárias são locais. Mantém o CAD editável intocado.
python3 - <<'PY'
import sys
sys.path.insert(0,'revisao09/modelo')
from exportar import numerico,construir
numerico(list(construir().global_parts()))
PY
python3 "$dir/capa.py"
python3 "$dir/trilha.py"
if [[ ${1:-} == --previa ]]; then exec python3 "$dir/previa.py"; fi
python3 "$dir/render.py" --duplo "${op[@]}"
exec python3 "$dir/publicar.py"
