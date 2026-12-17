"""Trilha instrumental original, efeitos sincronizados e mixagem.

As notas, os timbres e os ruídos são produzidos aqui. Nenhuma amostra de
biblioteca ou áudio das filmagens entra na mixagem.
"""

import json
import math
import re
import subprocess
import sys
from collections import defaultdict
from functools import lru_cache
from math import pi
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

BASE = Path(__file__).resolve().parent
WORK = BASE.parents[1] / ".local/r09/filme"
WORK.mkdir(exist_ok=True, parents=True)
DADOS = json.loads((BASE / "tempos.json").read_text())
FPS = DADOS["fps"]
FS = 24000
T = FS // FPS
N = DADOS["total"] * T
CAP = defaultdict(list)
for f in DADOS["planos"]:
    CAP[f["cap"]].append(f)
FAIXA = WORK / "musica.flac"
SONS = WORK / "efeitos.flac"
MIX = WORK / "mixagem.flac"


def seno(x):
    return np.sin(x * (2 * pi))


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def tempo(d):
    return np.arange(round(FS * d), dtype=np.float32) / FS


def fator(db):
    return 10.0 ** (db / 20)


def borda(v):
    v = np.clip(v, 0, 1)
    return v * v * (3.0 - 2.0 * v)


def rms(v):
    return np.sqrt(np.mean(v**2))


def pan(x, valor):
    ang = (valor + 1.0) * pi / 4.0
    return np.stack([math.cos(ang) * x, math.sin(ang) * x], axis=1)


def por(a, inicio, b, v=1.0, p=0):
    k = int(round(inicio * FS))
    j = max(0, -k)
    c = min(len(b), len(a) - k)
    if c <= j:
        return
    arr = b[j:c]
    if arr.ndim == 1:
        arr = pan(arr, p)
    a[k + j : k + c] += arr * v


def filtro(x, band, modo="bandpass", ordem=2):
    return signal.sosfilt(signal.butter(ordem, band, btype=modo, fs=FS, output="sos"), x, axis=0).astype("f4")


@lru_cache(192)
def nota(n, kind):
    f = hz(n)
    if kind == "baixo":
        t = tempo(0.94)
        a = f * t + 0.009 * seno(2.5 * t)
        return (
            (0.72 * seno(a) + 0.26 * seno(2 * a) + 0.126 * seno(3 * a) * np.exp(-10 * t))
            * borda(t / 0.018)
            * np.exp(-4.8 * t)
            * borda((0.94 - t) / 0.21)
        )
    if kind == "vidro":
        t = tempo(3.1)
        a = f * t + 0.021 * seno(2.41 * t)
        v = (
            0.86 * seno(a + 0.04 * np.exp(-81 * t)) * np.exp(-1.8 * t)
            + 0.23 * seno(2.001 * a) * np.exp(-3 * t)
            + 0.13 * seno(a * 3.018) * np.exp(-6.7 * t)
            + 0.069 * seno(4.017 * a) * np.exp(-10 * t)
        )
        return v * borda(t / 0.007) * borda((3.1 - t) / 0.24)
    if kind == "gota":
        t = tempo(0.91)
        a = f * t - 0.026 * np.exp(-47 * t)
        return (
            (seno(a) + 0.18 * seno(a * 1.986) * np.exp(-8 * t))
            * borda(t / 0.006)
            * np.exp(-7.3 * t)
            * borda((0.91 - t) / 0.07)
        )
    if kind == "pulso":
        t = tempo(0.48)
        return (
            seno(t * f + 0.18 * (1 - np.exp(-47 * t)))
            * np.exp(-15.0 * t)
            * borda(t / 0.003)
            * borda((0.48 - t) / 0.08)
        )
    if kind == "toque":
        t = tempo(1.27)
        a = f * t - 0.19 * np.exp(-4.0 * t)
        return (
            (seno(a) + 0.29 * seno(1.98 * a) + 0.18 * seno(3 * a))
            * np.exp(-3.7 * t)
            * borda(t / 0.043)
            * borda((1.27 - t) / 0.15)
        )


def ar(n, d, rng):
    t = tempo(d)
    f = hz(n)
    r = rng.random(8)

    def corda(i):
        a = (
            f * t * (1.0 + (2 * i - 1) * 0.0019)
            + r[i]
            + 0.065 * seno((0.19 + 0.13 * r[2 + i]) * t + r[6 - i])
        )
        b = f * t * (1.0 - (2 * i - 1) * 0.0006) + r[4 + i] + 0.032 * seno(t * 0.73 + r[1])
        return (
            0.47 * seno(a)
            + 0.58 * seno(b)
            + 0.198 * seno(2 * a + 0.074 * seno(0.23 * t))
            + 0.072 * seno(3 * b)
            + 0.042 * seno(5 * a)
        ) * (0.85 + 0.15 * seno(t * (0.31 + 0.014 * i) + 0.4 * r[0] + 0.47 * i))

    env = borda(t / (1.03 + r[3] * 0.43)) * borda((d - t) / 2.32)
    return np.column_stack([corda(0) * env, corda(1) * env])


def cauda(rng, d=2.6):
    t = tempo(d)
    u = np.stack([filtro(rng.standard_normal(len(t)), (200, 3900), ordem=3) for _ in range(2)], axis=1)
    u *= np.float32(np.exp(-t * 2.83) * borda((t - 0.019) / 0.045) * borda((d - t) / 0.19))[:, None]
    return u / np.sqrt((u**2).sum(axis=0))


def reverbera(x, rng, level=0.25):
    y = x.copy()
    impulse = cauda(rng)
    for j in (0, 1):
        y[:, j] += signal.oaconvolve(x[:, j], impulse[:, j])[: len(x)] * level
    return y


# A primeira nota é o baixo. A terça e a nona variam entre capítulos.
CH = {
    "Dm9": (38, 53, 57, 60, 64),
    "Dm": (38, 50, 53, 57, 62),
    "F": (41, 53, 57, 60, 67),
    "C": (36, 52, 55, 60, 62),
    "C/E": (40, 52, 55, 60, 64),
    "G": (43, 50, 55, 59, 62),
    "Am": (33, 52, 57, 60, 64),
    "As": (33, 52, 57, 62, 64),
    "B": (34, 50, 53, 57, 60),
    "Gm": (31, 50, 53, 58, 62),
    "Em": (40, 52, 55, 59, 62),
    "D": (38, 54, 57, 62, 64),
    "Cs": (36, 48, 55, 58, 62),
    "A": (33, 52, 55, 61, 64),
    "F/A": (33, 53, 57, 60, 65),
}
# Andamento, ciclos de oito tempos e atividade rítmica.
PARTES = [
    None,
    (86, "Dm9 B F C Gm As Dm9", 0.38),
    (93, "F/A C/E F Gm B C", 0.58),
    (96, "Dm C B Dm9", 0.72),
    (98, "Am F C G Am G", 0.65),
    (96, "Em Dm9 C As", 0.68),
    (81, "B Dm9 F C Gm F/A B C", 0.44),
    (87, "F C/E Dm9 B", 0.47),
    (105, "Dm Cs B As Dm A", 0.85),
    (84, "Gm F/A B C", 0.50),
    (108, "Am C F G Am Em F C/E", 0.95),
    (96, "Em Am F G", 0.62),
    (101, "Dm C As B F C/E Dm9", 0.75),
    (86, "B F/A C Dm9 B C F D", 0.55),
]
MOTIVOS = [(3, 4, 2, 1, 3), (4, 1, 3, 2, 1), (1, 3, 4, 3, 2), (3, 1, 2, 4, 3)]


def faixa(num):
    rng = np.random.default_rng(10527 + num)
    bpm, s, ritmo = PARTES[num]
    seq = s.split()
    beat = 60.0 / bpm
    frames = CAP[num][-1]["fim"] - CAP[num][0]["inicio"]
    dur = frames / FPS
    k = int(dur / (beat * 8) + 0.5)
    beat = dur / (8 * k)
    out = np.zeros((frames * T, 2), "f4")
    keys = np.zeros_like(out)
    buf = np.zeros_like(out)
    clap = tempo(0.088)
    hh = (
        filtro(rng.standard_normal(len(clap)), (3900, 8300), ordem=3)
        * np.exp(-49 * clap)
        * borda(clap / 0.008)
    )
    t0 = tempo(0.65)
    bum = (
        (seno(53 * t0 + 2.23 * (1.0 - np.exp(-32 * t0))) + 0.15 * seno(106 * t0))
        * np.exp(-9.4 * t0)
        * borda(t0 / 0.007)
        * borda((0.65 - t0) / 0.19)
    )
    for bar in range(k):
        base = bar * 8 * beat
        ultimo = num == 13 and bar == k - 1
        acorde = CH[seq[bar % len(seq)] if not ultimo else "D"]
        for j, n in enumerate(acorde):
            d = beat * 8 + 3.1 + rng.random() * 0.5
            por(out, base - 1.21 + 0.095 * j, ar(n, d, rng), [0.31, 0.27, 0.23, 0.19, 0.16][j])
        motivo = MOTIVOS[(num + bar // 2) % 4]
        if ultimo:
            for i, n in enumerate([38, 57, 62, 64, 69, 74]):
                por(keys, base + 0.26 * i, nota(n, "vidro"), 0.87 - 0.091 * i, (-0.35 + i * 0.14))
            continue
        for j, off in enumerate([0, 1.5, 2.5, 3.75, 5, 6.5, 7.5]):
            if j and rng.random() > 0.37 + ritmo * 0.5:
                continue
            n = acorde[motivo[j % 5]] + (12 if (j == 3 or (rng.random() < 0.22 and num not in (4, 8))) else 0)
            vel = (0.15 + (0.17 if j == 0 else 0.0) + 0.10 * rng.random()) * (0.79 + ritmo * 0.23)
            if bar % 4 == 2 and j > 2:
                continue
            if num == 1 and bar < 2:
                vel *= 1.39
            if num == 1 and base + off * beat > dur - 10:
                continue
            typ = "gota" if num in (8, 10, 12) and j > 0 else "vidro"
            por(keys, base + off * beat, nota(n, typ), vel, rng.uniform(-0.55, 0.55))
        for b in range(8):
            if num == 1 and ((bar == 0 and b < 5) or bar == k - 1):
                continue
            q = base + beat * b
            if b in (0, 4) or (ritmo > 0.6 and b in (2, 6)):
                por(buf, q, bum, 0.53 * ritmo if not b % 4 else 0.389 * ritmo)
            if b in [0, 2, 4, 6] or rng.random() < ritmo**2:
                por(buf, q, nota(acorde[0] + (12 if b in (3, 7) else 0), "baixo"), 0.35 * (ritmo + 0.5))
            if bar % 3 != 0 or num == 10:
                for h in range(2):
                    if rng.random() < ritmo * 0.89:
                        por(
                            buf,
                            q + beat * (0.5 + 0.26 * h),
                            hh,
                            0.046 + rng.random() * 0.036,
                            -0.26 if h else 0.26,
                        )
            if bar % 4 in (1, 2) and ritmo > 0.43 and rng.random() < 0.82:
                for h in (0, 0.5):
                    nn = acorde[1 + (int(b * 2 + h * 2) + bar) % 4]
                    por(keys, q + h * beat, nota(nn, "pulso"), 0.12 * ritmo, -0.45 if h else 0.45)
    out += reverbera(keys, rng, 0.38)
    out += buf
    # Ecos alternados de poucas repetições nas notas percutidas.
    for i in range(1, 4):
        lag = int(i * 0.75 * beat * FS)
        out[lag:] += keys[:-lag, :: (-1 if i % 2 else 1)] * 0.32**i
    out = filtro(out, 37, "highpass")
    out = filtro(out, 6700, "lowpass")
    out = out / max(rms(out), 0.001) * (0.031 + 0.004 * ritmo)
    tempo0 = np.arange(len(out)) / FS
    out *= (borda((dur - tempo0) / (0.34 if num != 13 else 1.65)) * borda((tempo0 + 0.003) / 0.33))[:, None]
    if num == 1:
        out *= (1.0 - 0.43 * borda((tempo0 - dur + 11.0) / 1.2))[:, None]
    return out


def musica():
    with sf.SoundFile(FAIXA, mode="w", channels=2, samplerate=FS, subtype="PCM_24") as out:
        for i in range(1, 14):
            a = faixa(i)
            assert np.isfinite(a).all() and np.max(abs(a)) < 0.98
            out.write(a)
            print("Partitura", i, len(a), flush=True)
    assert len(sf.SoundFile(FAIXA)) == N


def vento(rng, d=0.86, forte=1.0):
    t = tempo(d)
    u = t / d
    w = rng.standard_normal(len(t), "f4")
    eixo = 180 + 950 * np.exp(-(((u - 0.51) / 0.26) ** 2))
    core = filtro(w, [95.0, 594.0])
    aro = filtro(w, [1200.0, 4290.0])
    cauda = filtro(w, [93.0, 141.0])
    x = (
        (core * 0.6 + aro * 0.09 + cauda * 0.98)
        * np.exp(-(((u - 0.42) / 0.22) ** 2))
        * borda((1.0 - u) * 7)
        * borda(u * 8)
    )
    x += 0.022 * seno(np.cumsum(eixo) / FS) * np.sin(u * pi) ** 6
    x = x / max(0.0001, rms(x))
    return np.stack([x * (1 - u) ** 0.77, x * u**0.77], axis=1) * forte


def clique(rng, metal=False):
    t = tempo(0.126 if not metal else 0.29)
    som = filtro(rng.standard_normal(len(t), "f4"), (269.0, 4870.0)) * np.exp(-204 * t)
    som += 0.24 * seno(1450 * t) * np.exp(-121 * t)
    som += 0.49 * seno(248 * t) * np.exp(-88 * t)
    if metal:
        som += 0.31 * seno(1231 * t) * np.exp(-23 * t) + 0.151 * seno(2126 * t) * np.exp(-31 * t)
    return som * borda(t / 0.0013)


def impacto(d=1.53):
    t = tempo(d)
    v = seno(52 * t + 1.55 * (1 - np.exp(-26 * t))) + 0.23 * seno(105 * t + 0.6 * (1 - np.exp(-12 * t)))
    return v * borda(t / 0.013) * borda((d - t) / 0.45) * np.exp(-3.42 * t)


def efeitos():
    out = np.zeros((N, 2), "f4")
    rng = np.random.default_rng(2039142)

    def put(t, w, v=1.0, p=0.0):
        por(out, t, w, v, p)

    for n, cenas in CAP.items():
        off = cenas[0]["inicio"] / FPS
        if n > 1:
            put(off - 0.24, vento(rng, 0.93), 0.038)
            put(off + 0.21, impacto(), 0.079)
            put(off + 0.14, nota(CH[PARTES[n][1].split()[0]][2] + 12, "vidro"), 0.028, -0.19)
        for c in cenas:
            ini = c["inicio"] / FPS
            dur = (c["fim"] - c["inicio"]) / FPS
            mid = c["marcas"][1] / FPS
            nome = c["cena"]
            ref = c["id"]
            if ref in ("01-01", "01-04", "01-05", "13-10", "06-04", "08-03", "12-04"):
                put(ini + 0.07, impacto(), 0.108 if ref in ("01-01", "01-05") else 0.074)
            if ref in (
                "01-02",
                "01-03",
                "01-05",
                "01-07",
                "02-02",
                "02-06",
                "02-10",
                "04-03",
                "05-04",
                "05-07",
                "06-04",
                "06-14",
                "07-06",
                "08-09",
                "09-04",
                "10-03",
                "10-09",
                "12-04",
                "13-08",
                "13-10",
            ):
                put(ini - 0.28, vento(rng, 0.77), 0.025)
            if nome in ["n1", "n2", "n3", "n4"]:
                voltas = {"n1": 16, "n2": 4, "n3": 15, "n4": 3}[nome]
                # Mesmo perfil de curso das câmeras em primario.enrolar.
                s = np.linspace(0.0, 1.0, 901)
                for j in range(voltas):
                    u = np.interp((j + 1) / voltas, s * 0.73 + borda(s) * 0.27, s)
                    ini2 = ini + 0.16 + u * (dur - 0.96)
                    put(ini2, clique(rng), 0.032 * math.sqrt(16 / voltas), 0.28 + 0.19 * sinusoide(j))
                    if j in (0, voltas - 1):
                        put(ini2, nota(62 if not j else 69, "gota"), 0.038, 0.26)
                put(ini + 0.37, vento(rng, dur - 0.39), 0.012)
            if nome == "interno":
                for i in range(3):
                    put(ini + 0.56 + 0.84 * i, clique(rng, True), 0.073, 0.23)
                put(ini + 0.31, vento(rng, 3.8), 0.021)
            if nome == "revisao":
                for j in range(4):
                    put(ini + dur * 0.74 + 0.08 * j, clique(rng, True), 0.083, -0.4 + j * 0.21)
                put(ini + dur * 0.77, impacto(), 0.071)
            if nome in (
                "fase",
                "micro",
                "marca",
                "rotulos",
                "pu",
                "shunt",
                "nome",
                "mapa",
                "lm",
                "gota",
                "ouro",
                "pergunta",
                "ensaio",
            ):
                put(ini + 0.29, clique(rng), 0.057, -0.2)
            if ref in (
                "01-03",
                "02-03",
                "04-04",
                "04-05",
                "05-08",
                "05-10",
                "10-09",
                "10-11",
                "11-04",
                "11-09",
            ):
                put(ini + 0.11, clique(rng, True), 0.068, 0.11)
            if nome in (
                "passo",
                "pico",
                "seno",
                "soma",
                "limite",
                "pino4",
                "morto",
                "preto",
                "l121",
            ) or ref in ("12-05", "08-10", "07-03", "09-06"):
                pitch = CH[PARTES[n][1].split()[0]][2]
                put(mid - 0.054, nota(pitch + 12, "gota"), 0.035, 0.22)
            if ref == "12-03":
                put(ini + 1.42, clique(rng, True), 0.106)
                put(ini + 1.44, impacto(), 0.073)
            if ref in ("13-02", "13-03", "13-04"):
                put(ini + 0.13, nota([57, 60, 65][c["num"] - 2], "vidro"), 0.063, 0.25)
    # Abertura e assinatura de fechamento em ré.
    for t0, seq in [(0.0, [57, 64, 65, 69]), (N / FS - 3.87, [57, 62, 64, 69, 74])]:
        for i, nt in enumerate(seq):
            put(
                t0 + 0.12 + i * (0.18 if t0 == 0.0 else 0.39),
                nota(nt, "vidro"),
                0.061 - i * 0.003,
                -0.28 + i * 0.13,
            )
    # Processa por capítulo, com cauda de reverberação sobreposta.
    som = out.copy()
    imp = cauda(rng, 1.65)
    for j in range(2):
        som[:, j] += signal.oaconvolve(out[:, j], imp[:, j])[:N] * 0.18
    som[-FS * 2 :] *= borda(np.linspace(1.0, 0.0, FS * 2))[:, None]
    assert np.max(np.abs(som)) < 0.94
    sf.write(SONS, som, FS, subtype="PCM_24")


def sinusoide(i):
    return math.sin(i * 2.433)


def nivel(path):
    s = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(path),
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-vn",
            "-f",
            "null",
            "-",
        ],
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    txt = s.stderr.split("Summary:")[-1]
    db = float(re.search(r"\bI:\s+([0-9.-]+) LUFS", txt).group(1))
    pk = float(re.search(r"Peak:\s+([0-9.-]+) dBFS", txt).group(1))
    return db, pk


def mixar():
    voz, sr = sf.read(BASE / "narracao.flac", dtype="float32")
    assert sr == FS and len(voz) == N
    pad, sr = sf.read(FAIXA, dtype="float32")
    assert pad.shape == (N, 2) and sr == FS
    fx, sr = sf.read(SONS, dtype="float32")
    assert fx.shape == (N, 2) and sr == FS
    # Envoltória com antecipação para baixar a música suavemente durante as falas.
    janela = FS // 100
    env = np.sqrt(np.mean(np.pad(voz, (0, -N % janela)).reshape(-1, janela) ** 2, axis=1))
    r = ndimage.maximum_filter1d(env, 24, mode="nearest")
    m = ndimage.gaussian_filter1d(borda((r - 0.012) / 0.085), 14)
    m = 1.0 - 0.48 * m
    for off in range(0, N, FS * 30):
        end = min(N, off + FS * 30)
        pad[off:end] *= np.interp(np.arange(off, end) / janela, np.arange(len(m)), m)[:, None]
    # Timbres da partitura preservam espaço para os formantes da voz.
    pad -= 0.26 * filtro(pad, (1120.0, 4300.0))
    pad += fx * 0.83
    # Voz central. A correção de presença é pequena para preservar as sibilantes.
    voz += 0.063 * filtro(voz, (1500.0, 3550.0))
    print(
        "RMS da voz e do acompanhamento (dBFS)", 20 * np.log10(rms(voz)), 20 * np.log10(rms(pad)), flush=True
    )
    mix = pad + voz[:, None]
    tom = WORK / "pre.wav"
    sf.write(tom, mix, FS, subtype="FLOAT")
    lu, pk = nivel(tom)
    print("Antes da limitação", lu, pk, flush=True)
    ganho = -16.0 - lu
    engine = [
        "ffmpeg",
        "-y",
        "-nostdin",
        "-v",
        "error",
        "-i",
        str(tom),
        "-af",
        f"volume={ganho:.3f}dB,aresample=96000:resampler=soxr:precision=24,alimiter=limit=0.772:attack=6:release=78:level=false:latency=1,aresample=48000:resampler=soxr:precision=24,apad=whole_len={2 * N},atrim=end_sample={2 * N}",
        "-ar",
        "48000",
        "-sample_fmt",
        "s32",
        "-c:a",
        "flac",
        str(MIX),
    ]
    subprocess.run(engine, check=True)
    assert len(sf.SoundFile(MIX)) == N * 2
    lu, pk = nivel(MIX)
    print("Mixagem estéreo", lu, "LUFS • pico", pk, "dBTP", flush=True)
    assert abs(lu + 16) < 0.45 and pk <= -1.4
    tom.unlink()


if __name__ == "__main__":
    ops = sys.argv[1:] or ["musica", "efeitos", "mixar"]
    if "musica" in ops:
        musica()
    if "efeitos" in ops:
        efeitos()
    if "mixar" in ops:
        mixar()
