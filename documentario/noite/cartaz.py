"""Cartaz vertical em 2160 × 3840, com duas câmeras próprias."""

import numpy as np
from base import AQUI, OUT
from cenas import CYAN, INK, RED, WHITE, YELLOW
from cinema import Canvas
from graficos import centro, optica
from palco_noite import Noite
from PIL import Image


def tela(buffer):
    p = Canvas(buffer)
    p.c.scale(1920 / 1080, 1920 / 1080)
    return p


def cartaz(w=2160):
    g = Noite(w)
    g.only("CAM CABO LENTE")
    g.cam((0, -27, 0), 107, -25, 11, 0.47, 0.319, 12, 81, 0.05)
    g.glow("CAM/ir", RED, 4.55)
    g.lum = 0.95
    g.tom = "fc3448"
    g.grid = 1.0
    g.backbright = 1.21
    cima = g.render(0.76).copy()
    b = tela(cima)
    optica(b, g, 1.48)
    b.grad(0, 0, 1080, 341, [(0, INK, 0.8), (1, INK, 0)], True)
    b.finish()
    g.reset()
    g.hide("/chicote")
    g.cam((0, 0, 7.8), 134, 205, 43, 0.483, 0.721, -16, 74, 0.019)
    g.glow("J3", CYAN, 0.59)
    g.glow("XJ2", YELLOW, 0.45)
    g.tom = "12badf"
    g.grid = 1.24
    g.lum = 1.44
    g.backbright = 1.46
    baixo = g.render(1.0).copy()
    h = cima.shape[0]
    k0, k1 = round(h * 0.412), round(h * 0.586)
    alpha = np.linspace(0, 1, k1 - k0, dtype="f4")[:, None, None]
    cima[k0:k1] = (1 - alpha) * cima[k0:k1] + alpha * baixo[k0:k1]
    cima[k1:] = baixo[k1:]
    p = tela(cima)
    p.grad(
        0,
        717,
        1080,
        488,
        [(0, INK, 0), (0.39, INK, 0.9), (0.65, INK, 0.93), (1, INK, 0)],
        True,
    )
    p.halo(235, 919, 393, CYAN, 0.16)
    p.halo(933, 1012, 356, YELLOW, 0.12)
    p.grad(0, 1592, 1080, 328, [(0, INK, 0), (1, INK, 0.78)], True)
    centro(p, "DREAM ROUTER", 231, 121, WHITE, 1, 946, 540)
    centro(p, "22 V", 1048, 206, CYAN, 1, 396, 250)
    centro(p, "?", 1047, 188, WHITE, 1, 111, 532)
    centro(p, "54 V", 1048, 206, YELLOW, 1, 401, 825)
    centro(p, "PoE", 1769, 102, WHITE, 1, 310, 535)
    for x, y, x2, y2, c in (
        (89, 1738, 377, 1738, CYAN),
        (699, 1738, 991, 1738, YELLOW),
    ):
        p.fluxo([(x, y), (x2, y2)], 0.17, c, 0.93, 5, 137, 163)
    p.finish()
    img = Image.fromarray(cima).convert("RGB")
    img.save(OUT / "UDR_Noite_Capa.jpg", quality=96, subsampling=0, optimize=True)
    img.resize((540, 960), Image.Resampling.LANCZOS).save(
        AQUI / "capa.jpg", quality=94, subsampling=0, optimize=True
    )


if __name__ == "__main__":
    cartaz()
