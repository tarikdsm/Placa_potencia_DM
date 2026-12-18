"""Trailer vertical para Shorts. O filme principal independe desta montagem."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys

import numpy as np
import soundfile as sf
from edicao import escolher, som, split, stamp
from locucao import grava
from texto import ANIMA, BASE, FPS, LANG, SR, WORK, extenso, pares

TMP = WORK / "short"
TMP.mkdir(exist_ok=True, parents=True)
MONTAGEM = BASE / "short.json"


def texto():
    for raw in (BASE / "short.txt").read_text().splitlines():
        key, *cols = raw.split("\t")
        fala, leg = {}, {}
        for lg, line in zip(LANG, cols, strict=True):
            if lg in LANG[:2]:
                fala[lg] = [extenso(s, lg) for s in pares(line)]
            leg[lg] = pares(re.sub(r"\[([^\]~]+)~([^\]]+)\]", r"\1", line))
        yield {"key": key, "sub": leg, "speech": fala}


def vozes(sintese=False):
    shots = list(texto())
    if sintese:
        for s in shots:
            for lg in LANG[:2]:
                grava(s, lg)
    n = 0
    for j, s in enumerate(shots):
        takes = escolher(s, sintese)
        span = max(m["samples"] for m in takes.values()) / SR
        s["a"] = n
        n += round((span / 1.04 + (0.82 if j == len(shots) - 1 else 0.29)) * FPS)
        s["b"] = n
        s["takes"] = takes
        for lg, m in takes.items():
            m["tempo"] = 1.04
            m["offset"] = 0.071 + max(0, 0.31 * (span - m["samples"] / SR))
    frames = ((n + FPS - 1) // FPS) * FPS
    shots[-1]["b"] = frames
    for lg in LANG[:2]:
        v = np.zeros(frames * SR // FPS, "f4")
        for s in shots:
            m = s["takes"][lg]
            y = som(m, s, lg)
            start = round((s["a"] / FPS + m["offset"]) * SR)
            assert start + len(y) < round(s["b"] * SR / FPS)
            v[start : start + len(y)] = y
            m["cut_frame"] = round((start + m["cut"] / m["tempo"]) / SR * FPS)
        sf.write(TMP / f"voz_{lg}.flac", v, SR, subtype="PCM_24")
    filas = []
    for s in shots:
        tempos = {lg: m["cut_frame"] for lg, m in s["takes"].items()}
        filas.append(
            {
                "key": s["key"],
                "a": s["a"],
                "b": s["b"],
                "corte": round(np.mean(list(tempos.values()))),
                "tempos": tempos,
            }
        )
    MONTAGEM.write_text(json.dumps(filas, ensure_ascii=False, indent=1) + "\n")
    for lg in LANG:
        itens = []
        for s, d in zip(shots, filas):
            meio = d["tempos"].get(lg, d["corte"])
            for a, b, sub in [
                (d["a"], meio, s["sub"][lg][0]),
                (meio, d["b"], s["sub"][lg][1]),
            ]:
                assert b > a
                body = split(sub, lg)
                itens.append(
                    f"{len(itens) + 1}\n{stamp(round(a * 1000 / FPS))} --> {stamp(round(b * 1000 / FPS) - 34)}\n{body}\n"
                )
        (TMP / f"Short.{lg}.srt").write_text("\n".join(itens))
    print(f"Chamada de {frames / FPS} s")


def mix():
    sys.path.insert(0, str(ANIMA))
    from trilha import clique, impacto, nivel, por, vento

    plan = json.loads(MONTAGEM.read_text())
    n = plan[-1]["b"] * SR // FPS
    music, sr = sf.read(WORK / "musica.flac", dtype="float32", frames=n)
    assert sr == SR
    music *= 0.70
    rng = np.random.default_rng(4522)
    for j, s in enumerate(plan):
        t = s["a"] / FPS
        if j in (0, 4, 6):
            por(music, t, impacto(), 0.035)
        elif j in (1, 2, 7):
            por(music, t - 0.448, vento(rng), 0.042, 0.14)
        else:
            por(music, t, clique(rng, True), 0.052, -0.24)
    music[-SR:] *= np.linspace(1, 0, SR)[:, None] ** 1.3
    for lg in LANG[:2]:
        voz, sr = sf.read(TMP / f"voz_{lg}.flac", dtype="float32")
        temp = TMP / f"mix_{lg}.wav"
        sf.write(temp, music + voz[:, None], SR, subtype="FLOAT")
        level, _ = nivel(temp)
        final = TMP / f"audio_{lg}.flac"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-y",
                "-i",
                temp,
                "-map_metadata",
                "-1",
                "-af",
                f"volume={-15.16 - level:.03f}dB,aresample=96000:resampler=soxr:precision=26,alimiter=limit=0.768:attack=5:release=67:level=false:latency=1,aresample=48000:resampler=soxr:precision=26,apad=whole_len={n * 2},atrim=end_sample={n * 2}",
                "-sample_fmt",
                "s32",
                "-c:a",
                "flac",
                final,
            ],
            check=True,
        )
        assert sf.info(final).frames == 2 * n
        print(lg, nivel(final))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--narra", action="store_true")
    parser.add_argument("--som", action="store_true")
    parser.add_argument("--prova", action="store_true")
    parser.add_argument("--filme", action="store_true")
    a = parser.parse_args()
    if a.narra:
        vozes(True)
    if a.som:
        mix()
    if a.prova or a.filme:
        from retrato import renderizar

        renderizar(a.prova)


if __name__ == "__main__":
    main()
