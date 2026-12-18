"""Planos físicos em 9:16. Só recebem o tempo da animação em segundos e os modelos 3D."""

from math import pi, sin

import numpy as np
from base import DUR
from cinema import T1, ramp, travel, xyz

CYAN = "53f2dd"
YELLOW = "ffcc54"
RED = "ff4548"
CINZA = "b8d4e4"
SKY = "85ecff"
INK = "06111e"
WHITE = "f4f9ff"
CENTER = 0.47


def pt(g, ref, z=None):
    return g.point(ref, z) * np.array([1080 / 1920, 1920 / 1080])


def lamp(t):
    return 0.085 + 0.915 * ramp(0.22, 0.455, t)


def plug(t):
    return 33 * (1 - ramp(8.51, 9.34, t))


def volt(t):
    return ramp(5.18, 5.77, t)


def turns(t):
    return max(0, min(1, (t - 32.42) / 1.42))


def cena(g, t):
    g.reset()
    g.lum = 1.25
    g.grid = 0.61
    g.vign = 0.44
    g.tom = SKY
    if t < 4 or t >= 49.61:
        t = t - DUR if t >= 49.61 else t
        g.only("CAM CABO LENTE")
        v = travel((t + 0.38) / 4.38)
        q = ramp(0.22, 2.34, t)
        g.cam(
            (0, -40 + q * 23, 0),
            66 + q * 43 + v * 3,
            -11 + 32 * v,
            6 + 9 * v,
            CENTER,
            0.427,
            8 - 19 * v,
            76,
            0.036,
        )
        g.lum = 1.16 - 0.46 * lamp(t) + 0.19 * q
        g.glow("CAM/ir", RED, 4.35 * lamp(t))
        g.tom = "df3c62" if t > 0.3 else "ac455e"
    elif t < 7:
        u = (t - 4) / 3
        s = volt(t)
        target = (1 - s) * xyz("J3", 4.6) + s * xyz("XJ2", 4.6)
        g.cam(
            target,
            27 - 6 * u + 4 * sin(s * pi),
            28 - 56 * u,
            57 + 8 * u,
            CENTER,
            0.444,
            -16 + 24 * u,
            77,
            0.155,
        )
        g.glow("J3", CYAN, 0.51 * (1 - s), 0.42)
        g.glow("XJ2", YELLOW, 0.044 + 0.52 * s)
        g.tom = CYAN if s < 0.5 else YELLOW
    elif t < 11:
        u = travel((t - 7) / 4)
        a = ramp(7.18, 9.07, t)
        s = ramp(7.99, 9.27, t)
        g.only("UDR RJ")
        g.move("RJ", (0, plug(t), 0))
        g.cam(
            (0, 2.5 + 62 * s, 94 - 14 * s),
            213 - 154 * s + u * 10,
            6 + 129 * a + 34 * u,
            14 - 1.5 * a + 9 * s,
            CENTER,
            0.431,
            13 - 19 * u,
            78,
            0.018,
        )
        g.glow("UDR/aro", "178fff", 3.91)
        g.glow("UDR/rj2", CYAN, 0.21 + 1.15 * a)
        g.glow("RJ/fio", CYAN, 0.08 + 0.36 * ramp(9.31, 9.48, t))
        g.lum = 1.32
    elif t < 15:
        u = travel((t - 11) / 4)
        g.cam(
            (0, 0, 6.34),
            142 - 8 * u,
            -38 + 75 * u,
            52 - 23 * u,
            CENTER,
            0.424,
            5 - 12 * u,
            70,
            0.027,
        )
        a = ramp(12.10, 13.04, t)
        if a < 1:
            g.nuvem = -0.09 + 1.3 * ramp(10.84, 12.22, t)
            nube = g.render(t).copy()
            if a == 0:
                return nube
            g.nuvem = None
        g.hide("/chicote")
        g.opened(0.88 * (1 - ramp(12.83, 14.63, t)))
        g.scan = -0.38 + 1.8 * a
        img = g.render(t)
        if a < 1:
            # O modelo é revelado por uma linha de luz, sem distorção de imagens.
            line = round((-0.38 + 1.8 * a) * g.w)
            if line <= 0:
                return nube
            img[:, line:] = nube[:, line:]
        return img
    elif t < 20:
        u = travel((t - 15) / 5)
        f = ramp(16.02, 17.56, t)
        target = (1 - f) * xyz("XL2", 5) + f * xyz("XJ2", 3.9)
        g.cam(
            target,
            62 - 34 * f + 7 * sin(pi * u),
            -57 + 80 * u,
            39 + 29 * u,
            CENTER,
            0.388,
            16 - 26 * u,
            73,
            0.084,
        )
        g.glow("XJ2", YELLOW, 0.38 + 0.39 * ramp(17.35, 17.48, t), 0.53)
        g.glow("XL2", YELLOW, 0.11 * (1 - f))
        g.tom = YELLOW
    elif t < 32:
        # Silhueta do transformador, filiada às curvas, fica abaixo do gráfico.
        g.only("T1")
        g.hide("T1/T1_WHITE T1/T1_BLACK T1/T1_YELLOW")
        v = travel((t - 20) / 12)
        g.cam(
            T1,
            49 + v * 9,
            -58 + v * 106,
            37 - 25 * v,
            0.64,
            0.44,
            8 - 24 * v,
            74,
            0.038,
        )
        g.tom = CYAN
        g.lum = 0.81
    elif t < 36:
        v = travel((t - 32) / 4)
        s = ramp(32.025, 32.82, t)
        g.only("T1")
        g.hide("T1/T1_WHITE T1/T1_BLACK T1/T1_YELLOW")
        g.bobinas()
        for k, z in [
            ("ferrite_superior", 37),
            ("base", -38),
            ("ferrite_inferior", -39),
            ("faixa", 47),
            ("N3", 37),
            ("N4", 42),
            ("isolamento", 41),
            ("folha", 43),
        ]:
            g.move("T1/" + k, (0, 0, z * s))
        g.grow("T1/N2", 0.01 + 0.94 * turns(t))
        g.glow("T1/N2", CYAN, 0.8, 0.57)
        g.cam(
            T1,
            49 - 18 * s - 4 * v,
            -76 + 167 * v,
            26 - 19 * v,
            CENTER,
            0.445,
            -14 + 24 * v,
            75,
            0.056,
        )
        g.tom = CYAN
    elif t < 40.5:
        v = travel((t - 36) / 4.5)
        a = ramp(36.7, 38.74, t)
        target = xyz("XL2", 4.6) * (1 - a) + a * xyz("XJ2", 5.3)
        g.cam(
            target,
            24 + 8 * a + 38 * sin(a * pi),
            -32 + 68 * v,
            47 + 21 * v,
            CENTER,
            0.414,
            -4 + 15 * v,
            73,
            0.086,
        )
        g.glow("XL2", CYAN, 0.39 * (1 - a), 0.58)
        g.glow("XJ2", YELLOW, 0.69 * a)
        g.glow("J3", CYAN, 0.13 * a)
        g.tom = CYAN if a < 0.75 else YELLOW
    elif t < 45:
        u = travel((t - 40.5) / 4.5)
        a = ramp(41.9, 42.76, t)
        g.hide("/chicote")
        target = (1 - u) * np.array((8, 15, 5.6)) + u * np.array((-2, 7, 5.4))
        g.cam(
            target,
            116 + 23 * u,
            159 + 46 * u,
            62 - 24 * u,
            CENTER,
            0.376,
            4 - 14 * u,
            75,
            0.04,
        )
        g.glow("XJ2", YELLOW, 0.8, 0.58)
        g.glow("J3 T1", CYAN, 0.15 + 0.52 * a)
        g.glow("XL2", YELLOW, 0.39 + 0.26 * a)
        g.tom = CYAN
    else:
        u = travel((t - 45) / 4.61)
        g.hide("/chicote")
        g.cam(
            (0, 0, 12),
            181 + 42 * u,
            -29 + 83 * u,
            27 + 12 * u,
            CENTER,
            0.301,
            4 - 14 * u,
            79,
            0.02,
        )
        g.opened(0.17 + 1.07 * ramp(45, 48.93, t))
        g.lum = 1.38
        g.scan = -0.38 + 1.7 * ramp(45.09, 46.01, t)
    return g.render(t)
