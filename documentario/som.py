"""Partitura, ruídos de cena, mixagem e músicas sem material de terceiros."""

import json
import subprocess
import sys
from collections import defaultdict
from functools import lru_cache

import numpy as np
import soundfile as sf
from scipy import ndimage
from texto import ANIMA, BASE, DUR, FPS, LANG, OUT, SR, WORK

sys.path.insert(0, str(ANIMA))
from trilha import (
    CH,
    ar,
    borda,
    clique,
    filtro,
    hz,
    impacto,
    nivel,
    nota,
    por,
    reverbera,
    rms,
    seno,
    tempo,
    vento,
)

N = DUR * SR
plan = json.loads((BASE / "montagem.json").read_text())["planos"]
by_key = {s["key"]: s for s in plan}
chap = defaultdict(list)
for s in plan:
    chap[s["ch"]].append(s)
# Harmonias, andamento de referência e atividade rítmica por capítulo.
SEQ = [
    (96, "Dm9 F/A C B Dm9 As", 0.61),
    (86, "B F C/E Dm9 Gm As", 0.42),
    (100, "Dm Gm B F Am C", 0.72),
    (104, "Am G Dm9 F C G", 0.81),
    (97, "Em G Am C G D", 0.58),
    (110, "Dm B Am As Gm B Cs A", 0.84),
    (78, "F Am B C/E Dm9 F/A B C", 0.27),
    (91, "B Gm Dm C Gm As", 0.50),
    (106, "Dm Cs B A Dm As Gm A", 0.74),
    (83, "Am F Em Dm9 Gm As", 0.30),
    (86, "F C/E Dm9 B F/A Gm B C", 0.41),
    (99, "C G Am F C G Dm9 As", 0.76),
    (109, "Dm9 G C/E F Am C", 0.82),
    (92, "F Gm Am B C As", 0.48),
    (111, "Dm B Gm As Am B Cs A", 0.81),
    (84, "B Dm9 F/A C Gm As Dm9 D", 0.47),
]
NOTES = (
    (1, 3, 4, 2, 3, 1, 2, 4),
    (2, 3, 1, 2, 4, 3, 1, 2),
    (1, 4, 3, 2, 4, 2, 3, 1),
    (3, 1, 4, 2, 3, 2, 4, 1),
)


@lru_cache(80)
def keys(n):
    t = tempo(2.73)
    f = hz(n)
    a = t * f + 0.014 * seno(3.1 * t)
    s = np.zeros_like(t)
    for j, level in enumerate((0.82, 0.34, 0.185, 0.08, 0.049, 0.036, 0.018), start=1):
        s += (
            level * seno(a * j * (1 + 0.000071 * j * j)) * np.exp(-t * (1.9 + 0.52 * j))
        )
    return s * borda(t / 0.008) * borda((2.73 - t) / 0.37)


def section(i, rng):
    items = chap[i]
    d = (items[-1]["b"] - items[0]["a"]) / FPS
    bpm, pattern, drive = SEQ[i - 1]
    changes = pattern.split()
    bars = round(d * bpm / 240)
    beat = d / (bars * 4)
    y = np.zeros((round((d + 2.8) * SR), 2), "f4")
    # A frase de teclas reaparece com inversões e espaços a cada oito tempos.
    for bar in range(0, bars, 2):
        t0 = bar * 4 * beat
        ix = bar // 2
        end = bar + 2 >= bars
        chord = CH["D" if i == 16 and end else changes[ix % len(changes)]]
        for j, n in enumerate(chord[1:]):
            length = beat * (min(2, bars - bar) * 4) + 2.12
            s = ar(n, length, rng)
            por(y, t0 - 0.81 + j * 0.064, s, 0.088 * (1.0 - j * 0.114))
        energy = drive * (0.71 + 0.26 * np.sin(ix * 1.91))
        if i == 16 and end:
            energy = 0
        if i == 1 and bar < 2:
            energy *= 0.22
        for h in (0, 3.5, 5.5):
            b = h if ix % 2 == 0 else (4 if h == 3.5 else h)
            strength = 0.50 if h == 0 else 0.32
            por(
                y,
                t0 + b * beat,
                nota(chord[0] + (12 if h == 5.5 else 0), "baixo"),
                strength * (0.3 + energy),
            )
        phrase = NOTES[(ix // 2 + i) % 4]
        for j, b in enumerate((0, 1, 1.5, 2.75, 4.5, 5, 6, 7.5)):
            if b >= (bars - bar) * 4 or (j > 0 and rng.random() > 0.36 + drive * 0.55):
                continue
            n = chord[phrase[j]] + (12 if j in (2, 6) else 0)
            vel = 0.142 * (0.91 + 0.24 * rng.random()) * (1 if j in [0, 2, 5] else 0.73)
            if i == 16 and end and j > 2:
                continue
            direction = 0.49 * np.cos(2.41 * j + ix)
            sec = t0 + b * beat
            tune = keys(n) if (i + ix // 2) % 3 else nota(n, "vidro")
            por(y, sec, tune, vel, direction)
            por(y, sec + beat * 0.75, tune, 0.23 * vel, -direction)
        for j in range(16):
            when = t0 + j * beat / 2
            if j % 4 == 0:
                por(y, when, impacto(0.72), 0.13 * energy)
            if j % 8 == 4 and i not in (1, 7, 10, 16):
                t = tempo(0.19)
                hit = (
                    (
                        filtro(rng.standard_normal(len(t)), [320, 3300]) * 0.51
                        + seno(173 * t) * 0.38
                    )
                    * np.exp(-31 * t)
                    * borda(t / 0.003)
                )
                por(y, when, hit, 0.083 * energy, p=0.09)
            if drive > 0.5 and not end and j % 4 != 0:
                t = tempo(0.093)
                sand = (
                    filtro(rng.standard_normal(len(t)), [5100, 8950])
                    * np.exp(-61 * t)
                    * borda(t / 0.004)
                )
                por(
                    y,
                    when + 0.014 * rng.random(),
                    sand,
                    0.051 * energy,
                    p=(-1) ** j * 0.39,
                )
    y = reverbera(y, rng, 0.19)
    t = np.arange(len(y)) / SR
    y *= np.float32(borda(t / 0.89) * borda((d + 2.08 - t) / 2.65))[:, None]
    return y * (0.029 / rms(y))


def time(k):
    return by_key[k]["a"] / FPS


def music():
    rng = np.random.default_rng(325907)
    stem = np.zeros((N, 2), dtype="f4")
    for i, items in chap.items():
        print("Música", i, flush=True)
        por(stem, items[0]["a"] / FPS - 0.65, section(i, rng))
    # Um breve silêncio põe as perguntas e a transição do degrau em evidência.
    for key, length, amount in [
        ("aviso", 8, 0.68),
        ("enigma", 2.07, 0.63),
        ("passo5", 2, 0.67),
        ("minimo", 3.5, 0.74),
        ("cai22", 0.91, 0.62),
        ("abertos", 2.5, 0.41),
    ]:
        a = max(0, time(key) - 0.6)
        env = tempo(length + 1.6)
        i = int(a * SR)
        stem[i : i + len(env)] *= (
            1.0 - amount * borda(env / 0.72) * borda((env[-1] - env) / 0.83)
        )[:, None]
    # Resolução deliberada do acorde no plano de créditos.
    for j, midi in enumerate((38, 50, 57, 62, 64, 66, 74)):
        por(
            stem,
            DUR - 4.37 + 0.16 * j,
            nota(midi, "vidro"),
            (0.068 if j < 3 else 0.038),
            (-1) ** j * 0.37,
        )
    stem[:SR] *= borda(tempo(1) / 0.35)[:, None]
    stem[-3 * SR :] *= borda((3 - tempo(3)) / 2.5)[:, None]
    sf.write(WORK / "musica.flac", stem, SR, subtype="PCM_24")


def effects():
    rng = np.random.default_rng(57000)
    fx = np.zeros((N, 2), "f4")
    for i, items in chap.items():
        t = items[0]["a"] / FPS
        if i > 1:
            por(fx, t - 0.265, vento(rng, 0.935), 0.031)
        por(fx, t + 0.03, impacto(), 0.065)
    for k in [
        "quatro",
        "nome",
        "rede",
        "explodir",
        "nuvem",
        "verso",
        "laminado",
        "via",
        "tht",
        "montagem",
        "parB",
        "aba",
        "transferir",
        "abrir",
        "folha",
        "pretoAlto",
        "dreno",
        "passo5",
        "opto",
        "bifurca",
        "lm",
        "alto",
        "flutua",
        "voltar",
        "degrau",
        "cai22",
        "juntar",
        "campo",
        "resposta",
    ]:
        assert k in by_key
        por(
            fx, time(k) - 0.18, vento(rng, 0.68)[:, :: (-1 if len(k) % 2 else 1)], 0.016
        )
    for k in [
        "dois",
        "enigma",
        "camera",
        "resina",
        "pasta",
        "forno",
        "tht",
        "vazio",
        "fusivel",
        "diferenca",
        "parA",
        "parB",
        "comando",
        "rampa",
        "transferir",
        "pino4",
        "aberta",
        "marcaD",
        "familia",
        "dx",
        "comD",
        "amostra",
        "serie",
        "baixo",
        "alto",
        "pausa",
        "paralelo",
        "degrau",
    ]:
        assert k in by_key
        por(
            fx,
            time(k) + 0.19,
            clique(rng, k in ("tht", "parA", "parB", "pino4")),
            0.088,
            -0.16,
        )
    for k, n in (("n1", 16), ("n2", 4), ("n3", 15), ("n4", 3)):
        shot = by_key[k]
        d = (shot["b"] - shot["a"]) / FPS
        for j in range(1, n + 1):
            tm = time(k) + 0.25 + (d - 1.05) * j / n
            por(fx, tm, clique(rng, False), 0.029, 0.4 * sinpos(j, n))
            if j == n:
                por(fx, tm, nota(76, "gota"), 0.044, 0.27)
    for k in [
        "dois",
        "quatro",
        "poses",
        "registro",
        "altura",
        "mpx",
        "pico",
        "raiz",
        "mediaL",
        "limiteL",
        "dispersao",
        "passo40",
        "passo5",
        "comD",
        "duplaref",
        "percentual",
        "limiar",
        "potencia",
        "minimo",
        "recupera",
        "fim",
    ]:
        assert k in by_key
        t = by_key[k]["corte"] / FPS
        por(fx, t, nota(74 if k != "minimo" else 62, "gota"), 0.052, 0.2)
    for k in ("nuvem", "registro", "picoD", "pretoAlto", "partidati"):
        t = tempo(1.62)
        drift = seno(142 * t + 586 * t * t) * borda(t / 0.15) * borda((1.62 - t) / 0.8)
        por(fx, time(k) + 0.12, drift, 0.012, -0.33)
    for k in ("enigma", "abrir", "coss", "limiar", "degrau", "cai22", "resposta"):
        por(fx, time(k) + 0.115, impacto(), 0.092)
    fx[:SR] *= borda(tempo(1) / 0.11)[:, None]
    sf.write(WORK / "efeitos.flac", fx, SR, subtype="PCM_24")


def sinpos(j, n):
    return np.sin(j * 2 * np.pi / n)


def mix(l):
    v, sr = sf.read(WORK / f"voz.{l}.flac", dtype="float32")
    assert sr == SR and len(v) == N
    bed, sr = sf.read(WORK / "musica.flac", dtype="float32")
    fx, sr = sf.read(WORK / "efeitos.flac", dtype="float32")
    # Redução suave de fundo, com antecipação de 120 ms.
    size = SR // 100
    env = np.sqrt(np.mean(v.reshape(-1, size) ** 2, axis=1))
    env = ndimage.maximum_filter1d(env, 24, mode="nearest")
    env = ndimage.gaussian_filter1d(borda((env - 0.009) / 0.083), 13)
    for j in range(0, N, SR * 10):
        end = min(N, j + SR * 10)
        bed[j:end] *= np.interp(
            np.arange(j, end) / size, np.arange(len(env)), 1.06 - 0.61 * env
        )[:, None]
    bed -= 0.27 * filtro(bed, [900, 4800])
    bed += fx * 0.83
    print(
        l,
        "Voz / fundo dBFS",
        20 * np.log10(rms(v)),
        20 * np.log10(rms(bed)),
        flush=True,
    )
    # O arquivo para dublagem inclui o mesmo arranjo e os mesmos efeitos.
    scratch = WORK / f"pre.{l}.wav"
    sf.write(scratch, bed + v[:, None], SR, subtype="FLOAT")
    level, peak = nivel(scratch)
    out = OUT / f"UDR_Audio_{l}.flac"
    cmd = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-loglevel",
        "error",
        "-i",
        str(scratch),
        "-map_metadata",
        "-1",
        "-af",
        f"volume={-15.3 - level:.03f}dB,aresample=96000:resampler=soxr:precision=26,alimiter=limit=0.774:attack=5:release=74:level=false:latency=1,aresample=48000:resampler=soxr:precision=26,apad=whole_len={2 * N},atrim=end_sample={2 * N}",
        "-sample_fmt",
        "s32",
        "-c:a",
        "flac",
        str(out),
    ]
    subprocess.run(cmd, check=True)
    assert sf.info(out).frames == 2 * N and sf.info(out).channels == 2
    lu, peak = nivel(out)
    print(l, lu, "LUFS", peak, "dBTP", flush=True)
    assert -15.8 <= lu <= -14.8 and peak <= -1.3
    scratch.unlink()


if __name__ == "__main__":
    alg = sys.argv[1:] or ["musica", "efeitos", *LANG[:2]]
    if "musica" in alg:
        music()
    if "efeitos" in alg:
        effects()
    for l in LANG[:2]:
        if l in alg:
            mix(l)
