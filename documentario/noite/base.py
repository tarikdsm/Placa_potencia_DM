"""Montagem independente do Short da câmera, sem ler nenhum vídeo."""

import csv
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))
from texto import ANIMA, LANG, ROOT, WORK, extenso, pares

sys.path.append(str(ANIMA))

TMP = WORK / "noite"
OUT = ROOT / "resultados/UDR_Noite"
for directory in (OUT, TMP):
    directory.mkdir(exist_ok=True, parents=True)
FPS = 30
YOUTUBE = "https://www.youtube.com/watch?v=kKs-EwNNY8I"
CANAL = "https://www.youtube.com/@tarikdsm"
REPO = "https://github.com/tarikdsm/Placa_potencia_DM"
AUDIO = LANG[:2]
SIM = ROOT / "revisao09/simulacao/resultados"


def roteiro():
    with (AQUI / "roteiro.tsv").open(encoding="utf-8") as src:
        for item in csv.DictReader(src, delimiter="\t"):
            fala, sub = {}, {}
            for lg in LANG:
                linhas = pares(item[lg])
                assert len(linhas) == 2 and all(linhas)
                if lg in AUDIO:
                    fala[lg] = [extenso(line, lg) for line in linhas]
                sub[lg] = [
                    re.sub(r"\[([^~\]]+)~[^\]]+\]", r"\1", line) for line in linhas
                ]
            yield {"key": item["cena"], "speech": fala, "sub": sub}


# Um compasso a 120 bpm dura dois segundos. Cada corte cai numa batida.
CORTES = [0, 4, 7, 11, 15, 20, 24, 27, 32, 36, 40.5, 45, 50]
DUR = CORTES[-1]
TOTAL = FPS * DUR
