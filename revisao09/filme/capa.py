"""Cartaz derivado dos mesmos sólidos, materiais e câmera do filme."""

from arte import GRAY, NAVY, WHITE, Tela, bezier
from grafia import TAGS, YLW
from motor import AQUA, BASE, GOLD, ORANGE, Filme3D
from PIL import Image


def produto(g, num=1):
    g.reset()
    g.grid = 1.21
    g.vign = 0.46
    g.backbright = 1.22
    if num == 1:
        g.cam((-4, -0.4, 7.1), 171, -20, 51, 0.746, 0.489, 2, 59, 0.048)
        g.hide("/chicote")
        g.lum = 1.28
    elif num == 2:
        g.cam((-23.0, -7.0, 10), 59.0, -17, 55, 0.704, 0.473, -3, 60, 0.19)
        g.glow("T1/T1_YELLOW", GOLD, 1.18, 0.89)
    elif num == 3:
        g.only("T1")
        g.hide(TAGS)
        g.bobinas()
        g.cam((-29.85, -0.75, 16.2), 100.0, -25, 14, 0.72, 0.507, -17, 75, 0.008)
        for tag, dz in [
            ("faixa", 20),
            ("ferrite_superior", 13),
            ("base", -7),
            ("ferrite_inferior", -6),
            ("N4", 4.5),
        ]:
            g.move("T1/" + tag, (0.0, 0.0, dz))
        g.hide("T1/isolamento T1/folha T1/carretel")
        g.glow("T1/N2", AQUA, 0.9).glow("T1/N3", ORANGE, 0.75)
        g.lum = 1.25
    ar = g.render(0.0)
    p = Tela(ar)
    p.dark("l", 1.0, 0.61 if num != 3 else 0.58)
    p.grad(0, 0, 1920, 231, [(0, NAVY, 0.55), (1, NAVY, 0)], True)
    p.grad(0, 861, 1920, 219, [(0, NAVY, 0), (1, NAVY, 0.81)], True)
    if num == 2:
        p.txt("UniFi Dream Router", 80, 201, 58, WHITE, 1.0, 700)
        p.txt("O TERCEIRO", 72, 439, 126, WHITE, 1.0, 800)
        p.txt("FIO", 67, 716, 305, GOLD, 1.0, 800)
        pt = g.point(YLW)
        x, y = pt
        p.halo(x, y, 167, GOLD, 0.46)
        p.dot(x, y, 72, GOLD, 1, 7)
        curve = bezier((562, 720), (776, 851), (x - 330, y + 216), (x - 78, y + 35))
        p.trace(curve, GOLD, 10)
        p.arrow(*curve[-1], -0.496, GOLD, 1.0, 25)
        p.txt("POR DENTRO DA FONTE", 82, 924, 44, GRAY, 1.0, "mono")
    else:
        p.cap("ENGENHARIA REVERSA", 95, 203, 754, AQUA, 1.0, 47)
        p.txt("Por dentro", 75, 442, 158, WHITE, 1, 800, maxw=823, shadow=True)
        p.txt("da fonte", 70, 657, 202, GOLD, 1, 800, maxw=811, shadow=True)
        p.line(90, 743, 371, 743, WHITE, 5, 0.92)
        p.txt("UniFi Dream Router", 87, 858, 73, WHITE, 1, 800, maxw=735, shadow=True)
        if num == 1:
            x, y = g.point("T1", 16.65)
            p.halo(x, y, 238, GOLD, 0.12)
    p.finish()
    return Image.fromarray(ar).convert("RGB")


if __name__ == "__main__":
    g = Filme3D(2560, 1440, 4, 2944)
    for v in [1, 2, 3]:
        im = produto(g, v)
        path = BASE / ("capa.jpg" if v == 1 else "capa_fio.jpg" if v == 2 else "capa_t1.jpg")
        im.resize((1920, 1080), Image.Resampling.LANCZOS).save(path, quality=94, subsampling=0, optimize=True)
