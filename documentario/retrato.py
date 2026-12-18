"""Planos próprios com câmera em 9:16 e áreas reservadas para a interface dos Shorts."""

from __future__ import annotations

import json
import os
import subprocess
from math import cos, pi, sin

import numpy as np
from chamada import MONTAGEM, TMP, texto
from cinema import (
    AQUA,
    BLUE,
    GOLD,
    GRAY,
    ICE,
    NAVY,
    ORANGE,
    T1,
    WHITE,
    Canvas,
    ease,
    font,
    ramp,
    xyz,
)
from palco import Estudio
from PIL import Image
from texto import FPS, LANG, OUT

# isort: split
from grafia import indutor


def ponto(g, x):
    return g.point(x) * [1080 / 1920, 1920 / 1080]


def linebreak(s):
    words = s.split()

    def w(row):
        return font(row, 54, 800).measureText(row)

    if w(s) < 884:
        return s
    best = 1e6
    for j in range(1, len(words)):
        x, y = " ".join(words[:j]), " ".join(words[j:])
        score = abs(w(x) - w(y))
        if words[j - 1].lower() in (
            "a",
            "o",
            "do",
            "da",
            "the",
            "a",
            "of",
            "e",
            "em",
            "pela",
            "pela",
            "no",
        ):
            score += 139
        if words[j] == "V." or words[j] == "V":
            score += 600
        if score < best:
            result = x + "\n" + y
            best = score
    return result


def cena(g, k, u, s):
    g.reset()
    g.vign = 0.372
    g.grid = 0.44
    q = u * 0.38 + ramp(0, 1, u) * 0.62
    color = AQUA
    if k == "gancho":
        g.only("T1/carretel T1/N1 T1/N2")
        g.bobinas()
        g.cam(
            T1,
            33 - 5 * q,
            -25 + 119 * q,
            21 - 9 * q,
            0.484,
            0.452,
            -18 + 25 * q,
            74,
            0.051,
        )
        g.grow("T1/N2", 0.112 + 0.831 * ramp(0, 0.544, u))
        g.glow("T1/N2", AQUA, 0.97, 0.46)
        heading = ("4 ESPIRAS|4 TURNS", "2 SAÍDAS?|2 OUTPUTS?")
    elif k == "modelo":
        g.cam(
            (0, 1, 7.5),
            161 - 27 * q,
            -29 + 65 * q,
            35 + 18 * q,
            0.486,
            0.462,
            -14 + 11 * q,
            66,
            0.03,
        )
        g.opened(0.78 * (1 - ramp(0.061, 0.786, u)))
        g.hide("/chicote")
        g.lum = 1.34
        g.scan = 1.34 * u - 0.15
        heading = ("DREAM ROUTER", "FONTE EM 3D|3D POWER SUPPLY")
        color = ICE
    elif k == "pulso":
        g.only("T1")
        g.hide("T1/T1_WHITE T1/T1_BLACK T1/T1_YELLOW")
        g.bobinas()
        dis = ramp(0.051, 0.532, u)
        for group, dz in [
            ("faixa", 41),
            ("ferrite_superior", 35),
            ("ferrite_inferior", -36),
            ("base", -32),
            ("folha", 32),
            ("isolamento", 36),
            ("N3", 29),
            ("N4", 33),
        ]:
            g.move("T1/" + group, (0, 0, dis * dz))
        g.cam(
            T1,
            47 - 16 * dis,
            -38 + 92 * q,
            29 - 13 * dis,
            0.48,
            0.451,
            -17 + 30 * q,
            67,
            0.097,
        )
        g.glow("T1/N1", ORANGE, 0.41 * (1 - s), 0.622)
        g.glow("T1/N2", AQUA, 0.18 + 0.79 * s)
        heading = ("FLYBACK", "4 ESPIRAS|4 TURNS")
        color = GOLD
    elif k == "branco":
        target = (1 - s) * xyz("J3") + s * xyz("XJ2")
        g.cam(
            target,
            29 - 5 * q,
            24 - 48 * q,
            51 + 11 * q,
            0.467,
            0.45,
            -8 + 18 * q,
            70,
            0.16,
        )
        g.glow("J3", AQUA, 0.65 * (1 - s), 0.5)
        g.glow("XJ2", BLUE, 0.163 + 0.55 * s)
        heading = ("22 V", "? V")
    elif k == "segredo":
        move = ramp(0.255, 0.702, u)
        target = (1 - move) * xyz("XJ2", 4.8) + move * xyz("XL2", 6.27)
        g.cam(
            target,
            25 + 34 * sin(move * pi),
            -22 + 41 * q,
            55 - 16 * q,
            0.477,
            0.453,
            9 - 23 * q,
            76,
            0.136,
        )
        g.glow("XL2", GOLD, 0.17 + 0.32 * move, 0.51)
        g.glow("XJ2", BLUE, 0.63 * (1 - move))
        heading = ("54 V", "O INDUTOR|THE INDUCTOR")
        color = BLUE
    elif k in ("carga", "soma"):
        g.only("XL2")
        lo = k == "carga"
        az = 23 if lo else -62
        g.cam(
            xyz("XL2", 4.1),
            26.6,
            az - 85 * q,
            29 + 15 * sin(pi * q),
            0.471,
            0.405,
            -5 if lo else 2,
            70,
            0.035,
        )
        g.glow("XL2", AQUA if lo else BLUE, 0.11 + 0.332 * (q if lo else 1 - q))
        color = AQUA if lo else BLUE
        heading = ("CORRENTE|CURRENT", "SOBE|RISING") if lo else ("22 V + 32 V", "54 V")
    elif k == "rede":
        g.only("UDR")
        g.cam(
            (0, 42, 89),
            178 - 47 * q,
            151 + 46 * q,
            12 - 6 * q,
            0.476,
            0.462,
            -14 + 18 * q,
            79,
            0.022,
        )
        g.glow("UDR/aro", BLUE, 3.87)
        for j in (2, 3):
            g.glow("UDR/rj" + str(j), AQUA, 0.77)
        color = BLUE
        heading = ("54 V", "PoE")
    else:
        assert k == "convite"
        g.only("CAM CABO")
        g.cam(
            (0, -6, 0),
            135 - 16 * q,
            22 - 43 * q,
            15 - 6 * q,
            0.485,
            0.445,
            -8 + 12 * q,
            75,
            0.029,
        )
        light = ramp(0.12, 0.35, u)
        g.lum = 1.12 - 0.46 * light
        g.backbright = 1 - 0.47 * light
        g.glow("CAM/ir", "ff3830", 3.77 * light)
        color = GOLD
        heading = ("E A CARGA?|LOAD SPIKE?", "VÍDEO COMPLETO|FULL VIDEO")
    g.tom = color
    return g.render(u * 4.0), heading, color


def overlay(pic, g, shot, words, frame, u, sec, lg, heading, color, total):
    destino = pic.copy()
    p = Canvas(destino)
    p.c.scale(1920 / 1080, 1920 / 1080)
    k = shot["key"]
    dt = (frame - shot["a"]) / FPS
    remaining = (shot["b"] - frame) / FPS
    a = 0.85 + 0.15 * ease(dt / 0.175)
    s1 = frame >= shot["tempos"][lg]
    p.grad(0, 0, 1080, 580, [(0, NAVY, 0.98), (0.6, NAVY, 0.96), (1, NAVY, 0)], True)
    p.grad(0, 1123, 1080, 797, [(0, NAVY, 0), (0.299, NAVY, 0.94), (1, NAVY, 1)], True)

    def tr(s):
        return s.split("|")[-1 if lg == "en" else 0]

    label = heading[1] if sec >= 0.5 else heading[0]
    sz = 155 if len(tr(label)) > 6 else 207
    top = (
        "MODELO 3D|3D MODEL"
        if k not in ("soma", "convite")
        else "CÁLCULO IDEAL|IDEAL MODEL"
        if k == "soma"
        else "TESTE VIRTUAL|VIRTUAL TEST"
    )
    p.txt(tr(top), 508, 190, 38, GRAY, a, "mono", "c", 868)
    p.txt(tr(label), 510, 390 + 12 * (1 - a), sz, color, a, 800, "c", 891, shadow=True)
    if k in ("branco", "segredo") and (k == "branco" or u < 0.259):
        p.focusring(
            *ponto(g, "J3" if k == "branco" and sec < 0.5 else "XJ2"),
            169,
            color,
            0.85,
            dt,
        )
    if k in ("carga", "soma"):
        p.fluxo(indutor(159, 1241, 710, 6), dt, color, 0.98, 4, 63, 178)
        p.txt("+" if k == "carga" else "−", 108, 1229, 59, WHITE, 1, 800, "c")
        p.txt("−" if k == "carga" else "+", 918, 1229, 59, WHITE, 1, 800, "c")
    if k == "rede":
        for j in range(2):
            v = ponto(g, (0, 58, 79 - j * 17))
            p.focusring(*v, 66, AQUA, 0.799, dt)
    if k == "convite":
        for phi in np.arange(10) * pi / 5:
            x, y = ponto(g, (20 * cos(phi), -41.4, 20 * sin(phi)))
            p.halo(x, y, 76, "ff462c", 0.49 * ramp(0.12, 0.35, u))
            p.dot(x, y, 7, "ffdfcc", ramp(0.12, 0.35, u))
    row = linebreak(words[lg][int(s1)])
    by = 1423 - 34 * row.count("\n")
    p.txt(row, 506, by, 54, WHITE, 0.998, 800, "c", 886, spacing=1.24, shadow=True)
    p.bar(79, 1578, 856, frame / total, color, 0.91, 6)
    if remaining < 0.19 and k != "convite":
        right = 1080 * ease(1 - remaining / 0.19)
        p.grad(
            1080 - right,
            0,
            189,
            1920,
            [(0, color, 0.025), (0.42, color, 0.179), (1, color, 0)],
        )
    if k == "convite" and remaining < 0.56:
        p.ret(0, 0, 1080, 1920, NAVY, 1 - ramp(0, 0.56, remaining))
    p.finish()
    return destino


def renderizar(teste):
    plan = json.loads(MONTAGEM.read_text())
    total = plan[-1]["b"]
    w = 540 if teste else 1080
    g = Estudio(w, 4, altura=w * 16 // 9)
    images = []
    procs = {}
    if not teste:
        for lg in LANG[:2]:
            file = TMP / f"UDR_Short_{lg}.mp4"
            procs[lg] = subprocess.Popen(
                [
                    "ffmpeg",
                    "-y",
                    "-nostdin",
                    "-v",
                    "error",
                    "-f",
                    "rawvideo",
                    "-pix_fmt",
                    "rgba",
                    "-s",
                    "1080x1920",
                    "-r",
                    str(FPS),
                    "-i",
                    "pipe:0",
                    "-i",
                    str(TMP / f"audio_{lg}.flac"),
                    "-map",
                    "0:v:0",
                    "-map",
                    "1:a:0",
                    "-map_metadata",
                    "-1",
                    "-filter_threads",
                    "2",
                    "-vf",
                    "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1",
                    "-c:v",
                    "libx264",
                    "-profile:v",
                    "high",
                    "-crf",
                    "15.4",
                    "-g",
                    "48",
                    "-bf",
                    "2",
                    "-threads",
                    "5",
                    "-colorspace",
                    "bt709",
                    "-color_trc",
                    "bt709",
                    "-color_primaries",
                    "bt709",
                    "-color_range",
                    "tv",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "384k",
                    "-ar",
                    "48000",
                    "-movflags",
                    "+faststart",
                    "-metadata:s:a:0",
                    "language=" + ("por" if lg == "pt-BR" else "eng"),
                    str(file),
                ],
                stdin=subprocess.PIPE,
            )
    try:
        for shot, lines in zip(plan, texto(), strict=True):
            assert lines["key"] == shot["key"]
            length = shot["b"] - shot["a"]
            frames = (
                [shot["a"] + int(t * length) for t in (0.23, 0.775)]
                if teste
                else range(shot["a"], shot["b"])
            )
            for i in frames:
                u = (i - shot["a"]) / length
                s = ramp(-0.23, 0.221, (i - shot["corte"]) / FPS)
                pic, header, c = cena(g, shot["key"], u, s)
                for lg in LANG[:2]:
                    arr = overlay(
                        pic, g, shot, lines["sub"], i, u, s, lg, header, c, total
                    )
                    if teste:
                        if (u < 0.5) == (lg == "pt-BR"):
                            images.append(
                                Image.fromarray(arr).resize(
                                    (216, 384), Image.Resampling.LANCZOS
                                )
                            )
                    else:
                        procs[lg].stdin.write(arr.data)
            print(shot["key"], shot["b"], total, flush=True)
    finally:
        for proc in procs.values():
            proc.stdin.close()
        for proc in procs.values():
            assert proc.wait() == 0
    if teste:
        sheet = Image.new("RGB", (216 * 6, 384 * 3))
        for j, im in enumerate(images):
            sheet.paste(im, (j % 6 * 216, j // 6 * 384))
        sheet.save(TMP / "prova.jpg", quality=94)
    else:
        for lg in LANG[:2]:
            filename = f"UDR_Short_{lg}.mp4"
            os.replace(TMP / filename, OUT / filename)
