"""Camada vetorial internacional e código QR para a página pública do projeto."""

import itertools
from functools import lru_cache
from math import cos, pi, sin

import cv2
import numpy as np
import skia
from base import CANAL, CORTES, DUR, REPO
from cenas import CINZA, CYAN, INK, RED, SKY, WHITE, YELLOW, cena, lamp, pt, turns, volt
from cinema import Canvas, arco, pg, ramp
from curvas import tracar


def sai(q):
    return 1.0 - ramp(0.08, 0.50, q)


def entra(q):
    return ramp(0.50, 0.92, q)


def centro(p, title, y, sz, c=WHITE, a=1.0, w=837, x=496, fam=800):
    return p.txt(title, x, y, sz, c, a, fam, "c", w, shadow=True)


def sombra(p, top=454, bottom=1067):
    p.grad(
        0,
        0,
        1080,
        top + 94,
        [(0, INK, 0.995), (0.50, INK, 0.95), (0.76, INK, 0.73), (1, INK, 0)],
        True,
    )
    p.grad(
        0,
        bottom,
        1080,
        1920 - bottom,
        [(0, INK, 0), (0.337, INK, 0.948), (0.611, INK, 0.992), (1, INK, 1)],
        True,
    )


def animar_foco(p, x, y, r, c, t, a=1):
    p.halo(x, y, r * 1.32, c, 0.057 * a)
    p.dot(x, y, r, c, 0.31 * a, 2)
    for j in range(4):
        ang = j * pi / 2 + 0.17 * t
        q = arco(x, y, r, r, ang - 0.31, ang + 0.31, 20)
        p.trace(q, INK, 12, 0.53 * a)
        p.trace(q, c, 6, 0.96 * a)
    p.dot(x, y, r + 3 + 22 * (t % 1), c, 0.46 * a * (1 - t % 1), 2.7)


def selos(p, t, valor):
    # Duas cores e duas letras permitem distinguir as saídas sem depender da cor.
    for i, (x, n, c) in enumerate(((250, "22 V", CYAN), (740, "54 V", YELLOW))):
        a = 1.0 if valor is None else 1 - 0.726 * abs(valor - i)
        if valor is not None:
            p.halo(x, 285, 296, c, 0.134 * a**3)
        centro(p, n, 355, 166 if valor is None else 146 + 27 * a, c, a, 369, x)
        if valor is None:
            h = 384 + 9 * sin(3.2 * t + i)
            p.trace([(x - 20, h), (x, h + 15), (x + 20, h)], c, 7, 0.89)
    if valor is None:
        centro(p, "?", 341, 119, WHITE, 1, 100)
    else:
        p.line(493, 242, 493, 357, CINZA, 3, 0.49)


def optica(p, g, t):
    # Geometria axial da frente da câmera. Reflexos e LEDs seguem a projeção 3D.
    l = lamp(t)
    for i in range(10):
        phi = i * 0.2 * pi
        x, y = pt(g, (20 * cos(phi), -41.39, 20 * sin(phi)))
        rad = np.linalg.norm(
            pt(g, (20 * cos(phi) + 1.94, -41.39, 20 * sin(phi))) - [x, y]
        )
        q = l * (0.87 + 0.12 * cos(phi + t))
        p.halo(x, y, rad * 6.2, RED, 0.55 * q)
        p.halo(x, y, rad * 2.57, "ff4229", 0.86 * q)
        p.dot(x, y, rad * 0.74, "ff7e5d", q)
        p.dot(x, y, rad * 0.43, "fff6de", q)
        p.line(x - rad * 2.7, y, x + rad * 2.7, y, "ff996c", 1.5, 0.45 * q)
    x, y = pt(g, (0, -45, 0))
    rr = np.linalg.norm(pt(g, (8.3, -44.32, 0)) - [x, y])
    p.halo(x, y, rr * 1.03, "010a16", 0.93)
    p.halo(x - 0.24 * rr, y - 0.25 * rr, rr * 0.8, "71a2ff", 0.39)
    p.halo(x + 0.14 * rr, y + 0.44 * rr, rr * 0.4, SKY, 0.21)
    for r in (0.48, 0.75, 0.96):
        theta = np.linspace(0.82, 2.24, 47)
        v = np.column_stack(
            (
                r * 9.2 * np.cos(theta),
                np.full_like(theta, -44.65),
                r * 9.2 * np.sin(theta),
            )
        )
        p.trace(g.proj(v) * [1080 / 1920, 1920 / 1080], SKY, 2.34, 0.29)
    p.halo(x - 0.31 * rr + sin(t) * 21, y - 0.25 * rr, rr * 0.28, "f3f8ff", 0.29)
    p.dot(x - 0.31 * rr + sin(t) * 21, y - 0.25 * rr, rr * 0.049, "f2ffff", 0.86)
    p.ret(0, 0, 1080, 1920, RED, 0.084 * np.exp(-(((t - 0.406) / 0.089) ** 2)))


def lente(p, g, t):
    optica(p, g, t)
    l = lamp(t)
    sombra(p, 380, 1069)
    centro(p, "DREAM ROUTER    /    PoE", 174, 42, WHITE, 1, 805, 497, "mono")
    selos(p, t, None)
    # Símbolo IR que se acende no primeiro tempo da trilha.
    x, y = 433, 1252
    p.halo(x, y, 80, RED, l * 0.45)
    p.dot(x, y, 13, RED, 0.43 + 0.57 * l)
    for q in [26, 39, 52]:
        p.trace(arco(x, y, q, q, -0.62, 0.62, 23), RED, 5, 0.58 + 0.41 * l)
    p.txt("IR", 513, 1275, 65, WHITE, 1, 800)


def conexoes(p, g, t):
    a = volt(t)
    for r, v, c in [("J3", 1 - a, CYAN), ("XJ2", a, YELLOW)]:
        x, y = pt(g, r, 4.2)
        animar_foco(p, x, y, 171 + 9 * sin(t * 3), c, t, v)
    sombra(p, 435, 980)
    centro(p, "DREAM ROUTER    /    PoE", 174, 42, WHITE, 1, 805, 497, "mono")
    selos(p, t, a)
    # Duas opções do palpite no próprio conector. Referências do modelo, sem pinagem.
    for k, alpha, x, c in [("J3", 1 - a, 240, CYAN), ("XJ2", a, 738, YELLOW)]:
        x1, y1 = pt(g, k, 4.4)
        p.trace([(x1, y1 + 176), (x1, 1113), (x, 1221)], c, 3.7, alpha)
        p.dot(x, 1221, 8, c, alpha)
        centro(p, k, 1312, 65, c, alpha, 265, x, "mono")


def ethernet(p, g, t):
    q = ramp(8.73, 9.17, t)
    s = ramp(9.28, 9.48, t)
    sombra(p, 424, 1042)
    centro(p, "UniFi", 189 - 9 * q, 51, SKY, sai(q))
    centro(p, "Dream Router", 356 - 15 * q, 154, WHITE, sai(q), 870)
    centro(p, "DREAM ROUTER", 182, 44, CINZA, entra(q), 780, 492, "mono")
    centro(p, "PoE", 395 + 22 * (1 - q), 215, CYAN, entra(q))
    x, y = pt(g, (0, 62, 79))
    if q > 0.05:
        animar_foco(p, x, y, 131, CYAN, t, q * (1 - 0.57 * s))
    if s > 0:
        # O traçado sai da porta na direção do cabo, com uma sequência de pulsos.
        pts = np.array(
            [
                (0, 76, 79),
                (0, 89, 79),
                (2, 103, 78),
                (18, 124, 63),
                (23, 125, 33),
                (25, 125, 1),
                (56, 123, -36),
                (75, 142, -64),
            ]
        )
        from scipy.interpolate import CubicSpline

        xyz = CubicSpline(np.arange(len(pts)), pts)(np.linspace(0, 5.45, 160))
        line = g.proj(xyz) * [1080 / 1920, 1920 / 1080]
        p.fluxo(line, t - 9.3, CYAN, 0.85 * s, 6, 111, 317, ramp(9.32, 10.02, t))
        p.grad(
            0,
            1285,
            1080,
            635,
            [(0, INK, 0), (0.36, INK, 0.9), (0.79, INK, 1), (1, INK, 1)],
            True,
        )
    if t < 9.11:
        p.line(363, 1264, 620, 1264, SKY, 3, 0.65 * (1 - q))
        for i in range(4):
            p.dot(
                414 + 51 * i,
                1264,
                9,
                SKY,
                (0.4 + 0.6 * abs(sin(i * 0.5 + t * 4))) * (1 - q),
            )
    else:
        p.halo(x, y, 192, CYAN, 0.41 * np.exp(-(((t - 9.36) / 0.14) ** 2)))
        centro(p, "Power over Ethernet", 1290, 67, WHITE, q, 802)


def placa(p, g, t):
    a = ramp(12.21, 12.73, t)
    sombra(p, 406, 1044)
    centro(p, "DREAM ROUTER", 181, 44, CINZA, 1, 740, 495, "mono")
    centro(p, "1,241,911", 348 - 13 * a, 151, WHITE, sai(a))
    centro(p, "POINTS", 429, 53, CYAN, sai(a), 660, 492, "mono")
    centro(p, "3D", 393 + 29 * (1 - a), 219, SKY, entra(a))
    centro(p, "11-03259-07", 1300, 55, WHITE, 1, 774, 494, "mono")
    # Um varrimento entre a nuvem fotogramétrica e a geometria.
    if 12.1 < t < 13.04:
        xx = 1080 * (-0.38 + 1.8 * ramp(12.1, 13.04, t))
        p.grad(xx - 75, 431, 144, 762, [(0, SKY, 0), (0.5, SKY, 0.256), (1, SKY, 0)])
        p.line(xx, 430, xx, 1194, SKY, 3, 0.89)


def carga(p, g, t):
    q = ramp(17.12, 17.53, t)
    a = ramp(15.03, 15.38, t)
    x, y = pt(g, "XJ2", 4.2)
    animar_foco(p, x, y, 139, YELLOW, t, 0.93 * q)
    sombra(p, 427, 861)
    centro(p, "SIMULATION", 183, 44, CINZA, 1, 702, 495, "mono")
    centro(p, "54 V", 376, 196, YELLOW)
    # 180 Ω em paralelo com mais 270 Ω. Carga agregada, sem alegar potência por porta.
    p.line(135, 1034, 859, 1034, YELLOW, 4, a)
    p.line(135, 1222, 859, 1222, CINZA, 4, a)
    for xx, c in [(135, YELLOW), (859, YELLOW)]:
        p.dot(xx, 1034, 7, c, a)
        p.dot(xx, 1222, 7, CINZA, a)
    for x, n, opacity in ((233, 180, 1), (632, 270, q)):
        if n == 180:
            p.line(x, 1034, x, 1082, YELLOW, 5, a)
        else:
            p.line(x, 1034, x, 1048, YELLOW, 5, a)
            p.dot(x, 1051, 5, WHITE, a)
            p.line(x, 1086, x - 49 * (1 - q), 1050, WHITE, 6, a)
            p.dot(x, 1086, 5, WHITE, a)
        p.line(x, 1188, x, 1222, WHITE, 4, a)
        p.ret(x - 22, 1086, 44, 102, INK, a, 3)
        p.ret(x - 22, 1086, 44, 102, YELLOW, a * (0.5 + 0.5 * opacity), 3, 5)
        p.txt(
            str(n) + " Ω",
            x + 46,
            1151,
            47,
            WHITE,
            a * (0.53 + 0.47 * opacity),
            800,
            "l",
            201,
            shadow=True,
        )
        if opacity > 0:
            p.fluxo(
                [(x, 1091), (x, 1181)],
                t - 0.52,
                YELLOW,
                0.76 * a * opacity,
                3.8,
                48,
                124,
            )
    centro(p, "180 Ω", 1324, 74, WHITE, sai(q))
    centro(p, "108 Ω", 1324, 78, YELLOW, entra(q))


def bobina(p, g, t):
    u = turns(t)
    v = ramp(33.83, 34.19, t)
    sombra(p, 464, 1036)
    centro(p, "ATQ27-455   /   T1", 182, 44, CINZA, 1, 820, 496, "mono")
    n = min(4, int(u * 4) + 1)
    centro(p, str(n) + "×", 400, 221, YELLOW, sai(v))
    centro(p, "22 V", 384, 182, CYAN, entra(v))
    for j in range(4):
        x = 246 + 166 * j
        a = ramp(0.25 * j, 0.25 * (j + 1), u)
        p.dot(x, 1184, 46, INK, 0.89)
        p.dot(x, 1184, 46, CYAN, 0.38, 3)
        if a > 0:
            p.trace(
                arco(x, 1184, 46, 46, -pi / 2, 2 * pi * a - pi / 2, 64), CYAN, 7, 0.96
            )
        centro(p, str(j + 1), 1202, 52, WHITE, 0.43 + 0.57 * a, 100, x)
    p.line(151, 1287, 842, 1287, CINZA, 3, 0.37)
    p.fluxo([(151, 1287), (842, 1287)], t - 32.42, CYAN, 0.84, 5, 149, 287, u)


def eleva(p, g, t):
    a = ramp(37.91, 38.55, t)
    x, y = pt(g, "XL2", 5.6)
    animar_foco(p, x, y, 197, CYAN, t, 0.78 * (1 - ramp(36.55, 37.45, t)))
    x, y = pt(g, "XJ2", 4.5)
    animar_foco(p, x, y, 142, YELLOW, t, a)
    sombra(p, 474, 957)
    centro(p, "BOOST   /   LM5121", 189, 45, WHITE, 1, 824, 496, "mono")
    centro(p, "22 V", 369, 156, CYAN, 1, 335, 252)
    centro(p, "54 V", 369, 156, YELLOW, 0.29 + 0.71 * a, 335, 738)
    p.arrowline(447, 318, 552, 318, WHITE, 0.95, 6, 18)
    # Ícone de indutor. O fluxo representa energia, não uma trilha escondida.
    curve = [(129, 1195), (282, 1195)]
    for j in range(4):
        curve.extend(arco(334 + j * 104, 1195, 52, 68, pi, 2 * pi, 45))
    curve.append((862, 1195))
    p.trace(curve, INK, 21, 0.79)
    p.fluxo(curve, t - 36, pg(CYAN, YELLOW, a), 1, 7, 126, 235 + 116 * a)
    p.dot(129, 1195, 13, CYAN, 1)
    p.dot(862, 1195, 13, YELLOW, 0.54 + 0.46 * a)
    centro(p, "XL2", 1317, 59, WHITE, 1, 727, 496, "mono")


def caminhos(p, g, t):
    a = ramp(40.71, 41.37, t)
    b = ramp(42.16, 42.76, t)
    # Mesmos nós do esquema proposto, em forma de diagrama de blocos.
    sombra(p, 377, 825)
    centro(p, "DREAM ROUTER    /    PoE", 166, 41, CINZA, 1, 783, 495, "mono")
    centro(p, "54 V", 344, 160, YELLOW, sai(b), 437, 409)
    centro(p, "22 V", 344, 160, CYAN, entra(b), 437, 409)
    centro(p, "I ↑", 341, 110, WHITE, entra(b), 254, 740)
    centro(p, "P ↑", 341, 110, WHITE, sai(b), 254, 740)
    x0, xj, x1 = 125, 307, 850
    y1, y2 = 1064, 1270
    p.dot(x0, y1, 12, CYAN)
    p.fluxo(
        [(x0, y1), (xj, y1)],
        t - 40.5,
        CYAN,
        0.96,
        4.8 + 5 * b,
        92 - 44 * b,
        165 + 259 * b,
    )
    p.dot(xj, y1, 12, WHITE)
    p.fluxo([(xj, y1), (x1, y1)], t - 40.5, CYAN, 0.96, 5, 108, 154)
    p.fluxo(
        [(xj, y1), (xj, y2), (459, y2)],
        t - 40.5,
        CYAN,
        0.96,
        5 + 4 * b,
        99 - 38 * b,
        164 + 218 * b,
    )
    p.arrow(839, y1, 0, CYAN, 1, 16)
    p.arrow(448, y2, 0, CYAN, 1, 14)
    p.ret(460, 1215, 181, 105, INK, 0.98, 17)
    p.ret(460, 1215, 181, 105, WHITE, 0.88, 17, 3)
    centro(p, "BOOST", 1287, 43, WHITE, 1, 149, 551, 800)
    p.fluxo(
        [(641, y2), (x1, y2)],
        t - 40.5,
        YELLOW,
        0.99,
        4 + 5 * a,
        99 - 41 * a,
        168 + 215 * a,
    )
    p.arrow(839, y2, 0, YELLOW, 1, 16)
    for c, tx, y, q in [(CYAN, "22 V", y1, b), (YELLOW, "54 V", y2, a)]:
        p.halo(x1 - 73, y - 54, 171, c, 0.16 * q)
        centro(p, tx, y - 38, 71 + 7 * q, c, 1, 236, 779)
    centro(p, "T1", 1007, 49, WHITE, 0.97, 178, x0, "mono")


@lru_cache(None)
def matriz():
    opts = cv2.QRCodeEncoder_Params()
    opts.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_Q
    q = cv2.QRCodeEncoder_create(opts).encode(REPO)
    # Mantém pelo menos quatro módulos brancos nas quatro margens.
    rows, cols = np.where(q == 0)
    code = np.pad(
        q[rows.min() : rows.max() + 1, cols.min() : cols.max() + 1],
        4,
        constant_values=255,
    )
    code = np.repeat(np.repeat(code, 9, axis=0), 9, axis=1)
    assert cv2.QRCodeDetector().detectAndDecode(code)[0] == REPO
    gray = np.stack((code, code, code, np.full_like(code, 255)), axis=2)
    return skia.Image.fromarray(gray, colorType=skia.kRGBA_8888_ColorType)


def convite(p, g, t):
    sombra(p, 306, 593)
    p.grad(0, 625, 1080, 232, [(0, INK, 0), (0.61, INK, 0.83), (1, INK, 0.87)], True)
    # QR estacionário, desenhado módulo por módulo em pixels inteiros.
    qr = matriz()
    x, y = 496 - qr.width() // 2, 859
    p.halo(497, 1026, 497, CYAN, 0.105)
    p.ret(x - 7, y - 7, qr.width() + 14, qr.height() + 14, WHITE, 1, 9)
    p.c.drawImage(qr, x, y)
    p.ret(98, 211, 132, 99, "f43f50", 1, 27)
    p.trace([(148, 234), (190, 260), (148, 287)], WHITE, 2, 1, close=True, fill=True)
    centro(p, "FULL VIDEO", 290, 86, WHITE, 1, 416, 483)
    centro(p, "20:00", 281, 52, CYAN, 1, 171, 816, "mono")
    centro(p, CANAL.rsplit("/", 1)[1], 807, 55, WHITE, 1, 813, 495, 800)
    centro(p, "GitHub", 1306, 65, WHITE, 1, 740, 495)
    centro(p, REPO.split("//")[1], 1370, 37, CINZA, 1, 832, 495, "mono")
    for j in range(2):
        h = 1020 + 45 * j + 12 * sin((t - 45) * 4)
        p.trace(
            [(170, h - 22), (213, h + 11), (256, h - 22)], CYAN, 10, 0.69 + j * 0.21
        )
    for j in range(2):
        h = 1020 + 45 * j + 12 * sin((t - 45) * 4)
        p.trace(
            [(732, h - 22), (775, h + 11), (818, h - 22)], CYAN, 10, 0.69 + j * 0.21
        )


def progresso(p, t):
    if t > DUR - 0.39:
        return
    # Uma régua discreta mantém a base livre para as legendas nativas.
    a = ramp(0.06, 0.33, t) * (1 - ramp(44.62, 44.96, t))
    if a < 0.005:
        return
    x0, y0, w = 89, 1443, 811
    cor = pg(CYAN, YELLOW, ramp(3, 7, t) * (1 - ramp(24, 27, t)))
    for i, j in itertools.pairwise(CORTES):
        x = x0 + w * i / DUR
        l = w * (j - i) / DUR - 7.5
        p.ret(x, y0, l, 5, WHITE, 0.255 * a, 2)
        p.ret(x, y0, l * max(0, min(1, (t - i) / (j - i))), 5, cor, 0.96 * a, 2)
    p.spark(x0 + t * w / DUR, y0 + 2, cor, a, 4.1)


def render(g, tempo):
    fim = tempo >= DUR - 0.39
    t = tempo - DUR if fim else tempo
    arr = cena(g, tempo)
    p = Canvas(arr)
    p.c.scale(1920 / 1080, 1920 / 1080)
    if t < 4:
        lente(p, g, t)
    elif t < 7:
        conexoes(p, g, t)
    elif t < 11:
        ethernet(p, g, t)
    elif t < 15:
        placa(p, g, t)
    elif t < 20:
        carga(p, g, t)
    elif t < 32:
        tracar(p, t)
    elif t < 36:
        bobina(p, g, t)
    elif t < 40.5:
        eleva(p, g, t)
    elif t < 45:
        caminhos(p, g, t)
    else:
        convite(p, g, t)
    progresso(p, tempo)
    for cut in (4, 7, 11, 15, 20, 32, 36, 40.5, 45, 49.61):
        if -0.11 < tempo - cut < 0.12:
            alpha = 1 - abs(tempo - cut) / 0.12
            xx = 1080 * (0.5 + (tempo - cut) * 5.4)
            p.grad(
                xx - 327,
                0,
                492,
                1920,
                [(0, SKY, 0), (0.6, SKY, 0.152 * alpha), (1, SKY, 0)],
            )
    p.finish()
    return arr, p.boxes
