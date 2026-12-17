"""Monta a linha do tempo, capítulos, legenda e locução seca reproduzível."""

import json
import math

import numpy as np
import scipy.signal as signal
import soundfile as sf
from voz import BASE, FPS, SAMPLERATE, WORK, gerar, roteiro

AMOSTRAS = SAMPLERATE // FPS
assert SAMPLERATE % FPS == 0


def bloco(txt):
    if len(txt) <= 39:
        return txt
    palavras = txt.split()
    scores = []
    for i in range(1, len(palavras)):
        a = " ".join(palavras[:i])
        b = " ".join(palavras[i:])
        if max(len(a), len(b)) > 41:
            continue
        custo = abs(len(b) - len(a)) * 0.4
        if a[-1] in ",.?!":
            custo -= 8
        if palavras[i - 1].lower() in "a o de em com um por do e da pela as dos um ou pelo na ao no".split():
            custo += 14
        if palavras[i] in ["para", "que", "quando", "onde", "e", "por", "se"]:
            custo -= 2
        if palavras[i - 1][-1].isdigit():
            custo += 20
        scores.append((custo, a + "\n" + b))
    assert scores, txt
    return min(scores)[1]


def carimbo(ms):
    h, t = divmod(ms, 3600000)
    m, t = divmod(t, 60000)
    s, t = divmod(t, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{t:03d}"


def main():
    c = roteiro()
    elenco = []
    try_engine = [None]
    audio = []
    pos = 0
    trechos = []
    livro = []
    # Os capítulos começam em quadro inteiro. A narração entra depois da transição.
    for i, cue in enumerate(c):
        som, t = gerar(cue, try_engine)
        pre = (1.12 if i == 0 else 0.66) if cue["num"] == 1 else 0
        if pre > 0:
            livro.append((pos, cue["titulo"]))
        endchap = i == len(c) - 1 or c[i + 1]["num"] == 1
        wait = cue["pausa"] + (0.18 if endchap else 0.0)
        n = math.ceil((len(som) / SAMPLERATE + wait + pre) * FPS)
        start = round(pre * SAMPLERATE)
        # Equalização de nível por frase. Exclui silêncio para manter as pausas naturais.
        filt = signal.sosfilt(signal.butter(2, 68, fs=SAMPLERATE, btype="highpass", output="sos"), som)
        rms = np.sqrt(np.mean(filt**2))
        gain = min(0.113 / max(1e-6, rms), 0.895 / np.max(np.abs(filt)))
        audio.append(np.pad(filt * gain, (start, n * AMOSTRAS - start - len(som))).astype("f4"))
        a = pos * AMOSTRAS + start
        z = a + len(som)
        shot = {k: cue[k] for k in ("id", "cap", "num", "cena", "titulo", "frases")}
        shot.update(
            inicio=pos, fim=pos + n, voz_inicio=round(a / AMOSTRAS, 4), voz_fim=round(z / AMOSTRAS, 4)
        )
        cuts = [a + x for x in t["starts"]]
        shot["marcas"] = [round(x / AMOSTRAS, 3) for x in cuts]
        elenco.append(shot)
        # O segundo bloco aparece poucos milissegundos antes do fonema inicial.
        bounds = [round(x * 1000 / SAMPLERATE) - 55 for x in cuts]
        fim = round(
            min((pos + n) * AMOSTRAS - 1320, z + min(wait * 0.76, 0.21) * SAMPLERATE) * 1000 / SAMPLERATE
        )
        bounds.append(fim)
        for j, frase in enumerate(shot["frases"]):
            trechos.append(
                (bounds[j], bounds[j + 1] - (40 if j + 1 < len(shot["frases"]) else 0), frase, cue["id"])
            )
        pos += n
    arr = np.concatenate(audio)
    sf.write(BASE / "narracao.flac", arr, SAMPLERATE, subtype="PCM_16")
    (BASE / "tempos.json").write_text(
        json.dumps(dict(fps=FPS, total=pos, planos=elenco), indent=1, ensure_ascii=False) + "\n"
    )
    lines = []
    stats = []
    t0 = 0
    for i, (a, b, txt, ref) in enumerate(trechos):
        assert a >= t0 and b > a, (a, b)
        t0 = b
        s = bloco(txt)
        stats.append((round(1000 * len(txt) / (b - a), 2), ref, round((b - a) / 1000, 3), txt))
        lines.append(f"{i + 1}\n{carimbo(a)} --> {carimbo(b)}\n{s}\n")
    (BASE / "Por_dentro_da_fonte.pt-BR.srt").write_text("\n".join(lines))
    (WORK / "cps.json").write_text(json.dumps(sorted(stats, reverse=True), indent=1, ensure_ascii=False))
    print("Leitura mais rápida", sorted(stats, reverse=True)[:4])
    print("Duração", len(arr) / SAMPLERATE, "s", pos, "quadros", len(lines), "legendas")
    print("Mínimo e máximo", min(k[2] for k in stats), max(k[2] for k in stats))
    caps = []
    ff = [";FFMETADATA1", "title=Por dentro da fonte do UniFi Dream Router", "language=por"]
    for idx, (a, nome) in enumerate(livro):
        x = a // FPS
        b = livro[idx + 1][0] if idx + 1 < len(livro) else pos
        caps.append(f"{x // 60:02d}:{x % 60:02d}  {nome}")
        ff += ["[CHAPTER]", f"TIMEBASE=1/{FPS}", f"START={a}", f"END={b}", f"title={nome}"]
    print("\n".join(caps))
    (BASE / "capitulos.txt").write_text("\n".join(caps) + "\n")
    (BASE / "capitulos.ffmeta").write_text("\n".join(ff) + "\n")
    texto = ["# Por dentro da fonte do UniFi Dream Router"]
    for shot in elenco:
        if shot["num"] == 1:
            cap = caps[shot["cap"] - 1].replace("  ", " · ", 1)
            texto.append("## " + cap)
        texto.append(" ".join(shot["frases"]))
    (BASE / "transcricao.md").write_text("\n\n".join(texto) + "\n")
    desc = BASE / "descricao.txt"
    anterior, separador, resto = desc.read_text().partition("\nCapítulos\n")
    if separador:
        _, espaco, posterior = resto.partition("\n\n")
        assert espaco
        desc.write_text(anterior + separador + "\n".join(caps) + espaco + posterior)


if __name__ == "__main__":
    main()
