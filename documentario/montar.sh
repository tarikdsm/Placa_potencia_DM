#!/usr/bin/env bash
# Recria os materiais desta edição localmente. Não publica no YouTube nem no GitHub.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/.."
export PATH="$PWD/.local/bin:$PWD/.venv/bin:$PATH"
export DM_REVISAO=09 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
dir=documentario
voz=.local/voz/venv/bin/python
case ${1:-} in
    --retomar) op=() ;;
    --montar) op=(--forcar) ;;
    *) echo "Use ./dm documentario --montar ou --retomar" >&2; exit 2 ;;
esac
if [[ ! -x "$voz" || ! -s .local/voz/kokoro-v1.0.onnx || ! -s .local/voz/voices-v1.0.bin ]]; then
    echo "Faltam os arquivos locais de voz. Consulte documentario/README.md." >&2
    exit 1
fi
for programa in ffmpeg ffprobe python3; do command -v "$programa" >/dev/null; done
sha256sum -c - <<'SOMAS'
7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  .local/voz/kokoro-v1.0.onnx
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  .local/voz/voices-v1.0.bin
SOMAS
python3 revisao09/filme/preparar.py
python3 - <<'PY'
import sys
sys.path.insert(0,'revisao09/modelo')
from exportar import numerico, construir
numerico(list(construir().global_parts()))
PY
"$voz" "$dir/locucao.py" pt-BR
"$voz" "$dir/locucao.py" en
"$voz" "$dir/edicao.py" --sintetizar
"$voz" "$dir/chamada.py" --narra
python3 "$dir/som.py"
python3 "$dir/youtube.py"
python3 "$dir/capas.py"
python3 "$dir/chamada.py" --som --filme
python3 "$dir/render.py" "${op[@]}"
python3 "$dir/entrega.py" --previa
python3 "$dir/entrega.py"
python3 "$dir/sala.py"
python3 "$dir/verificar.py" --extras
python3 "$dir/verificar.py" --completo
exec python3 "$dir/pacote.py"
