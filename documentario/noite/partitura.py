"""Música de 25 compassos e foley sintetizado. Todas as fontes de som são locais."""

import json
import subprocess
from functools import lru_cache
from math import pi

import numpy as np
import soundfile as sf
from base import AUDIO, DUR, OUT, TMP
from scipy import ndimage, signal
from trilha import nivel

FS = 48000
N = FS * DUR
TAU = 2 * pi
rng = np.random.default_rng(228054)
TAGS = {"en": "eng", "pt-BR": "por"}


def t(d):
    return np.arange(round(d * FS), dtype=np.float64) / FS


def seno(a):
    return np.sin(TAU * a)


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def borda(u):
    h = np.clip(u, 0, 1)
    return h * h * (3 - 2 * h)


def janela(x, ataque=0.004, soltar=0.05):
    return borda(x / ataque) * borda((x[-1] - x) / soltar)


def adicionar(dest, sec, buf, nivel, pan=0):
    pos = round(sec * FS)
    n = min(N - pos, len(buf))
    l = max(-pos, 0)
    if n <= l:
        return
    a = (pan + 1) * pi / 4
    dest[pos + l : pos + n] += buf[l:n, None] * (
        nivel * np.array([np.cos(a), np.sin(a)])
    )


def ruido(x, low, hi):
    b = signal.butter(3, [low, hi], fs=FS, btype="bandpass", output="sos")
    v = signal.sosfilt(b, rng.normal(size=len(x)))
    return v / (v.std() + 1e-8)


@lru_cache(None)
def corda(k, modo):
    f = hz(k)
    if modo == "sub":
        x = t(0.65)
        a = x * f - 0.027 * np.exp(-30 * x)
        y = seno(a) + 0.32 * seno(a * 2) + 0.25 * seno(a * 3) * np.exp(-3 * x)
        return janela(x, 0.019, 0.14) * np.exp(-4.6 * x) * np.tanh(1.2 * y)
    if modo == "cristal":
        x = t(1.68)
        a = x * f + 0.008 * seno(3 * x)
        y = (
            seno(a + 0.08 * seno(a * 2.01) * np.exp(-17 * x))
            + 0.22 * seno(2.003 * a) * np.exp(-5 * x)
            + 0.07 * seno(5.02 * a) * np.exp(-20 * x)
        )
        return janela(x, 0.008, 0.17) * np.exp(-4.1 * x) * y
    if modo == "lamina":
        x = t(0.28)
        return (
            janela(x, 0.002, 0.032)
            * (
                seno(x * f + 0.09 * seno(2.5 * x * f) * np.exp(-22 * x))
                + 0.18 * seno(2 * x * f)
            )
            * np.exp(-14 * x)
        )
    if modo == "nuvem":
        x = t(3.43)
        y = (
            seno(x * f - 0.013 * seno(2 * x))
            + 0.51 * seno((f * 1.003) * x)
            + 0.12 * seno(2.001 * f * x)
        )
        return janela(x, 0.65, 1.53) * y


def compor():
    fundo, arp, ritmo = [np.zeros((N, 2), dtype="f4") for _ in range(3)]
    # Ré menor. A pausa entre as respostas é preenchida apenas pelo eco do motivo.
    acordes = [
        (38, 53, 57, 64),
        (34, 53, 57, 62),
        (41, 53, 60, 64),
        (36, 52, 55, 62),
        (38, 53, 57, 64),
        (34, 50, 57, 62),
        (36, 52, 55, 62),
        (33, 52, 55, 61),
        (38, 53, 57, 64),
        (34, 53, 57, 62),
        (38, 53, 57, 64),
        (36, 52, 55, 62),
        (33, 52, 55, 61),
        (38, 53, 57, 64),
        (34, 53, 57, 62),
        (36, 52, 55, 62),
        (38, 53, 57, 64),
        (41, 53, 60, 64),
        (34, 50, 57, 62),
        (36, 52, 55, 62),
        (38, 53, 57, 64),
        (34, 50, 57, 62),
        (36, 52, 55, 62),
        (33, 52, 55, 61),
        (38, 53, 57, 64),
    ]
    x = t(0.48)
    kick = (
        janela(x, 0.002, 0.08)
        * np.exp(-10 * x)
        * (
            seno(53 * x - 1.47 * np.exp(-41 * x))
            + 0.25 * seno(110 * x) * np.exp(-20 * x)
        )
    )
    for j, (raiz, *notas) in enumerate(acordes):
        s = 2 * j
        leve = j in (0, 10, 11, 12, 15, 22, 24)
        for h, k in enumerate(notas):
            adicionar(
                fundo,
                s - 0.32 + 0.045 * h,
                corda(k, "nuvem"),
                0.68,
                (-0.73, 0.36, 0.79)[h] * (-1) ** j,
            )
        r = (0, 1.25) if leve else (0, 0.75, 1.25, 1.75)
        for h, o in enumerate(r):
            if 23.5 <= s + o < 26:
                continue
            adicionar(
                ritmo,
                s + o,
                corda(raiz + 12 * (h == 3), "sub"),
                1.56 if h == 0 else 1.04,
            )
        for o in (0,) if leve else (0, 1, 1.75) if j % 4 == 3 else (0, 1):
            if 23.6 <= s + o < 26:
                continue
            adicionar(ritmo, s + o, kick, 2.65 if o == 0 else 2.08)
        for h in range(8):
            now = s + h * 0.25
            if 23.5 < now < 26 or leve and h not in (1, 5):
                continue
            x = t(0.14 if h % 4 == 1 else 0.060)
            hat = (
                janela(x, 0.001, 0.015)
                * ruido(x, 6500, 13800)
                * np.exp(-x * (38 if h % 4 == 1 else 77))
            )
            adicionar(
                ritmo,
                now + 0.008 * (h % 2),
                hat,
                0.159 if h % 2 else 0.062,
                0.39 * (-1) ** (j + h),
            )
            if h % 4 == 2 and not leve:
                x = t(0.24)
                bat = (
                    janela(x, 0.001, 0.04)
                    * (
                        ruido(x, 1100, 8050) * 0.31
                        + seno(186 * x - 0.5 * np.exp(-88 * x)) * 0.75
                    )
                    * np.exp(-24 * x)
                )
                adicionar(ritmo, now + 0.012, bat, 0.98, -0.16)
        if j in (0, 1, 4, 6, 8, 13, 16, 18, 20, 23, 24):
            for i, (o, n) in enumerate(((0, 2), (0.375, 0), (0.75, 1), (1.5, 0))):
                if j == 0 and i < 2:
                    continue
                adicionar(
                    arp,
                    s + o,
                    corda(notas[n] + 12, "cristal"),
                    (0.85, 0.63, 0.72, 0.43)[i],
                    (-0.25, 0.3, 0.12, -0.45)[i],
                )
        elif not leve:
            for i, n in enumerate((0, 1, 2, 1, 0, 2, 1, 2)):
                adicionar(
                    arp,
                    s + i * 0.25,
                    corda(notas[n] + (12 if i in (3, 7) else 0), "lamina"),
                    0.62 if i % 2 else 0.39,
                    0.51 * np.sin(i * 2.43),
                )
    for i in range(1, 4):
        d = round(0.375 * i * FS)
        fondo = arp[:-d, ::-1] if i % 2 else arp[:-d, :]
        fundo[d:] += fondo * (0.37**i)
    # Acento de bumbo e pequenas aberturas na textura deixam a fala passar.
    pos = np.arange(N) / FS
    pump = 1 - 0.29 * np.exp(-(((pos % 1) / 0.16) ** 2))
    score = ritmo + 0.58 * arp + fundo * 0.37 * pump[:, None]
    score *= (1 - 0.74 * borda((pos - 23.45) / 0.72) * borda((26.1 - pos) / 0.57))[
        :, None
    ]
    return score


def foley():
    fx = np.zeros((N, 2), dtype="f4")
    for start in (
        0.12,
        0.235,
        4.05,
        5.56,
        9.32,
        12.5,
        15.08,
        17.4,
        20.02,
        24.04,
        27.4,
        32.15,
        36.05,
        40.55,
        42.32,
        45.15,
    ):
        x = t(0.092)
        tick = (
            janela(x, 0.0007, 0.018)
            * np.exp(-64 * x)
            * (0.78 * ruido(x, 1800, 9700) + seno(813 * x) + 0.54 * seno(1465 * x))
        )
        adicionar(fx, start, tick, 0.6, float(rng.uniform(-0.39, 0.39)))
    # As duas notas descendentes marcam as curvas, e as quatro ascendentes, o cobre.
    for start, n, pan in (
        (0.37, 71, -0.12),
        (0.47, 78, 0.24),
        (4, 74, -0.5),
        (5.57, 81, 0.44),
        (21.38, 72, 0.37),
        (25.17, 65, -0.36),
        (29.15, 69, 0),
        (45.1, 69, 0),
        (45.35, 76, 0.12),
        (47.44, 81, -0.21),
    ):
        adicionar(fx, start, corda(n, "cristal"), 0.94, pan)
    for j, n in enumerate((50, 57, 62, 65)):
        adicionar(fx, 32.49 + 0.3125 * j, corda(n, "lamina"), 1.46, -0.54 + 0.35 * j)
    for start, d, pan in (
        (0.5, 0.36, -0.3),
        (3.99, 0.44, 0.23),
        (7, 0.44, -0.32),
        (9.18, 0.55, 0.15),
        (11, 0.312, -0.25),
        (12.64, 0.36, 0.41),
        (15, 0.57, 0),
        (17.35, 0.38, 0.28),
        (20, 0.81, -0.15),
        (24, 0.36, 0.45),
        (26, 0.39, -0.26),
        (32, 0.64, 0.17),
        (36, 0.48, -0.41),
        (40.5, 0.45, 0.35),
        (45, 0.59, -0.16),
        (50, 0.39, 0.12),
    ):
        x = t(d + 0.14)
        swept = seno(77 * x + 270 * x**3 / (d * d))
        y = (
            (ruido(x, 220, 2600) * 0.32 + 0.24 * swept)
            * borda(x / d) ** 2
            * borda((d + 0.14 - x) / 0.18)
        )
        adicionar(fx, start - d, y, 0.71, pan)
    for start in (0.39, 7, 12.7, 17.47, 25.83, 32, 40.56, 45.06):
        x = t(1.09)
        impact = (
            janela(x, 0.003, 0.12)
            * (seno(53 * x - 2 * np.exp(-37 * x)) + 0.43 * seno(108 * x))
            * np.exp(-6.7 * x)
        )
        adicionar(fx, start, impact, 1.87)
    return fx


def ganho(y, rms):
    return y * (rms / np.sqrt(np.mean(y * y)))


def main():
    music = ganho(compor(), 0.025)
    fx = ganho(foley(), 0.0102)
    tempo = t(DUR)
    fade = janela(tempo, 0.004, 0.32)[:, None]
    for nome, dados in (("musica", music), ("efeitos", fx)):
        assert np.abs(dados).max() < 0.96
        sf.write(TMP / (nome + ".flac"), dados * fade, FS, subtype="PCM_24")
    resumo = {}
    for lg in AUDIO:
        voz, sr = sf.read(TMP / f"voz_{lg}.flac", dtype="f4")
        assert sr * DUR == len(voz) and sr * 2 == FS
        voz = signal.resample_poly(voz, 2, 1)
        db = np.sqrt((voz.reshape(-1, 480) ** 2).mean(axis=1))
        env = ndimage.gaussian_filter1d(
            ndimage.maximum_filter1d(np.minimum(1, db / 0.081), 19), 6.7
        )
        env = np.interp(np.arange(N) / 480, np.arange(len(env)), env)
        mix = voz[:, None] + fade * ((1 - 0.36 * env[:, None]) * music + fx)
        path = TMP / f"mix_{lg}.wav"
        sf.write(path, mix, FS, subtype="FLOAT")
        level = nivel(path)[0]
        master = TMP / f"final_{lg}.flac"
        filtros = f"volume={-14.6 - level:.03f}dB,aresample=96000:resampler=soxr:precision=26,alimiter=limit=0.789:attack=4:release=85:level=false:latency=1,aresample=48000:resampler=soxr:precision=26,apad=whole_len={N},atrim=end_sample={N}"
        cmd = ["ffmpeg", "-v", "error", "-y", "-nostdin", "-i"]
        subprocess.run(
            [
                *cmd,
                path,
                "-map_metadata",
                "-1",
                "-af",
                filtros,
                "-sample_fmt",
                "s32",
                "-c:a",
                "flac",
                master,
            ],
            check=True,
        )
        file = OUT / f"UDR_Noite_{lg}.m4a"
        subprocess.run(
            [
                *cmd,
                master,
                "-map_metadata",
                "-1",
                "-c:a",
                "aac",
                "-b:a",
                "320k",
                "-ar",
                "48000",
                "-metadata:s:a:0",
                "language=" + TAGS[lg],
                "-movflags",
                "+faststart",
                file,
            ],
            check=True,
        )
        assert sf.info(master).frames == N
        med, peak = nivel(file)
        resumo[lg] = {"LUFS": med, "dBTP": peak}
        print(lg, resumo[lg], flush=True)
    (TMP / "mixagem.json").write_text(json.dumps(resumo, indent=1) + "\n")


if __name__ == "__main__":
    main()
