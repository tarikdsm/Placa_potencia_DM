"""Correções curtas de andamento, marcação por fonemas e SRTs para celular."""

import json
from itertools import pairwise

import numpy as np
import soundfile as sf
from base import AQUI, AUDIO, CORTES, DUR, LANG, OUT, TMP, roteiro
from edicao import WEAK, escolher, som, stamp, width
from texto import SR

LIMITE = 30
LEGENDA = AQUI / "legendas"


def quebrar(txt, lg):
    if width(txt) <= LIMITE:
        return txt
    opções = []
    for k, ch in enumerate(txt):
        if lg != "zh-Hans" and ch != " ":
            continue
        a, b = txt[:k].strip(), txt[k:].strip()
        if not a or not b or max(width(a), width(b)) > LIMITE:
            continue
        if b[0] in "、。？！，," or (
            a[-1].isdigit() and b.split()[0].rstrip(".,!?") in {"V", "ms", "A"}
        ):
            continue
        if lg == "zh-Hans" and (a[-1].isascii() or b[0].isascii() or b[0] == "伏"):
            continue
        if a.endswith("Dream") and b.startswith("Router"):
            continue
        score = abs(width(a) - width(b))
        if a.split()[-1].lower() in WEAK[lg].split():
            score += 12
        if a[-1] in "。！？，?!,":
            score -= 5
        opções.append((score, a + "\n" + b))
    assert opções, txt
    return min(opções)[1]


def executar():
    LEGENDA.mkdir(exist_ok=True)
    voces = {l: np.zeros(DUR * SR, "f4") for l in AUDIO}
    legendas = {l: [] for l in LANG}
    modelo = []
    for cena, (a, b) in zip(roteiro(), pairwise(CORTES), strict=True):
        folha = {"key": cena["key"], "a": a, "b": b, "voz": {}, "corte": {}}
        takes = escolher(cena, False)
        for lg, m in takes.items():
            pre = 0.08
            livre = b - a - pre - 0.108
            m["tempo"] = max(1.0, m["samples"] / SR / livre)
            assert m["tempo"] < 1.09, (lg, cena["key"], m["tempo"])
            samples = som(m, cena, lg)
            offset = round(
                min(0.19, pre + max(0, livre - len(samples) / SR) * 0.29) * SR
            )
            start = round(a * SR) + offset
            end = start + len(samples)
            cut = (start + m["cut"] / m["tempo"]) / SR
            assert end < b * SR
            voces[lg][start:end] = samples
            folha["voz"][lg] = [round(v, 4) for v in [start / SR, cut, end / SR]]
        meio = np.mean([v[1] for v in folha["voz"].values()])
        for lg in LANG:
            l1, l2 = cena["sub"][lg]
            corte = folha["voz"].get(lg, (0, meio))[1] - 0.048
            # A margem nos idiomas traduzidos permite ler as frases mais extensas.
            maxtaxa = 11 if lg == "zh-Hans" else 15 if lg == "ko" else 18.8
            low = a + max(1.12, len(l1) / maxtaxa) + 0.035
            high = b - max(1.12, len(l2) / maxtaxa) - 0.035
            if low > high:
                print("Rever leitura", lg, cena["key"], round(low - high, 3))
            corte = round(max(low, min(high, corte)), 3)
            folha["corte"][lg] = corte
            for t0, t1, txt in ((a, corte, l1), (corte, b, l2)):
                start, end = round(t0 * 1000), round(t1 * 1000) - 33
                n = len(legendas[lg]) + 1
                texto = quebrar(txt, lg)
                legendas[lg].append(f"{n}\n{stamp(start)} --> {stamp(end)}\n{texto}\n")
        modelo.append(folha)
    for lg, v in voces.items():
        sf.write(TMP / f"voz_{lg}.flac", v, SR, subtype="PCM_24")
    for lg, rows in legendas.items():
        name = f"UDR_Noite.{lg}.srt"
        for pasta in (LEGENDA, OUT):
            (pasta / name).write_text("\n".join(rows), encoding="utf-8")
    (AQUI / "montagem.json").write_text(
        json.dumps(modelo, ensure_ascii=False, indent=1) + "\n"
    )


if __name__ == "__main__":
    executar()
