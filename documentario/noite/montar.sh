#!/usr/bin/env bash
# A montagem atua nos arquivos locais. Não envia nada ao canal nem ao GitHub.
set -euo pipefail
cd "$(dirname "$(realpath "$0")")/../.."
export PATH="$PWD/.local/bin:$PWD/.venv/bin:$PATH"
export DM_REVISAO=09 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=documentario/noite
for programa in ffmpeg ffprobe python3; do command -v "$programa" >/dev/null; done
if [[ ! -x .local/voz/venv/bin/python ]]; then
    echo 'Prepare o ambiente de voz descrito em documentario/README.md.' >&2
    exit 1
fi
sha256sum -c - <<'SUMS'
7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  .local/voz/kokoro-v1.0.onnx
bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  .local/voz/voices-v1.0.bin
SUMS
# Importa só a tipografia e o construtor geométrico.
python3 - <<'PY'
import sys
sys.path.insert(0,'revisao09/filme')
from preparar import fontes
fontes()
sys.path.insert(0,'revisao09/modelo')
from exportar import numerico, construir
numerico(list(construir().global_parts()))
PY
.local/voz/venv/bin/python "$d/vozes.py"
python3 "$d/montagem.py"
python3 "$d/partitura.py"
python3 "$d/publicacao.py"
python3 "$d/cartaz.py"
python3 "$d/renderizar.py"
python3 "$d/arquivos.py"
exec python3 "$d/conferir.py"
