"""Cartazes 16:9 em 4K, renderizados a partir dos mesmos grupos de objetos do filme."""

from __future__ import annotations

import argparse
from math import cos, sin

import numpy as np
from cinema import AQUA, BLUE, GOLD, NAVY, ORANGE, T1, WHITE, Canvas, bezier, font
from palco import Estudio
from PIL import Image
from texto import BASE, OUT, WORK

# isort: split
from arte import RECT, SAMP, rgba, sk
from grafia import TAGS as FIOS

LEMON = "ffda35"
TEAL = "4af7e0"
SKY = "58bcff"


def texto(
    p, text, x, y, tamanho, limite, cor="ffffff", peso=800, extra=5, centro=False
):
    size = tamanho
    face = font(text, size, peso)
    width = face.measureText(text)
    if width > limite:
        size *= limite / width
        face = font(text, size, peso)
        width = face.measureText(text)
    if centro:
        x -= width * 0.5
    for dy, gap, c, a in [
        (15, 24, "010814", 0.88),
        (3, 15, "010714", 0.93),
        (0, extra, cor, 1),
        (0, 0, cor, 1),
    ]:
        paint = sk.Paint(Color=rgba(c, a), AntiAlias=True)
        if gap:
            paint.setStyle(sk.Paint.kStrokeAndFill_Style)
            paint.setStrokeWidth(gap)
            paint.setStrokeJoin(sk.Paint.kRound_Join)
        p.c.drawString(text, x, y + dy, face, paint)
    return width


def seta(p, start, c1, c2, end, c=LEMON, scale=1):
    path = bezier(start, c1, c2, end, n=128)
    direction = path[-1] - path[-9]
    direction /= np.linalg.norm(direction)
    normal = np.array([direction[1], -direction[0]])
    head = np.array(end) - direction * 125 * scale
    v = np.diff(path, axis=0)
    v = v / np.linalg.norm(v, axis=1)[:, None]
    side = np.c_[v[:, 1], -v[:, 0]]
    pts = path[:-1]
    q = np.argmin(np.linalg.norm(pts - head, axis=1))
    w = scale * np.linspace(3.7, 24.7, q)[:, None]
    pts, side = pts[:q], side[:q]
    poly = np.vstack(
        [
            pts + side * w,
            head + normal * 72 * scale,
            end,
            head - normal * 72 * scale,
            (pts - side * w)[::-1],
        ]
    )
    p.trace(poly + [0, 11], "030917", w=29, close=True)
    p.trace(poly + [0, 11], "030917", close=True, fill=True)
    p.trace(poly, "030917", w=18, close=True)
    p.trace(poly, c, close=True, fill=True)


def camada(g, p, glow, alpha=1, rim=1):
    """A cobertura das amostras do framebuffer preserva as bordas dos sólidos."""
    img = g.render(0.0).copy()
    raw = np.frombuffer(g.albedo.read(), dtype="u1").reshape(img.shape)
    img[:, :, 3] = raw[::-1, :, 3]
    pic = sk.Image.fromarray(img, colorType=sk.ColorType.kRGBA_8888_ColorType)
    if rim:
        shadow = sk.ImageFilters.DropShadowOnly(0, 12, 36, 36, rgba(glow, alpha * 0.89))
        paint = sk.Paint(ImageFilter=shadow)
        p.c.drawImageRect(pic, RECT(0, 0, 1920, 1080), SAMP, paint)
    p.c.drawImageRect(pic, RECT(0, 0, 1920, 1080), SAMP, sk.Paint(Alphaf=alpha))
    return p


def fundo(g, spot, a=TEAL, b=BLUE):
    im = np.zeros((g.h, g.w, 4), np.uint8)
    im[:, :, 3] = 255
    p = Canvas(im)
    p.grad(0, 0, 1920, 1080, [(0, "041021", 1), (0.69, "06213b", 1), (1, "061022", 1)])
    p.halo(*spot, 1029, a, 0.61)
    p.halo(1577, 1019, 875, b, 0.492)
    p.halo(207, 35, 632, b, 0.238)
    rng = np.random.default_rng(9054)
    for i in range(73):
        x = rng.integers(-900, 1800)
        y = rng.integers(-100, 1200)
        d = rng.integers(0, 295)
        v = rng.integers(83, 517)
        pts = [(x, y), (x + v, y), (x + v + d, y - d), (x + v + d + 212, y - d)]
        p.trace(pts, "86d7f0", rng.uniform(1.2, 3.2), rng.uniform(0.03, 0.16))
        p.dot(*pts[-1], rng.uniform(4, 11), SKY, rng.uniform(0.09, 0.38), 2.5)
    for i in range(67):
        x, y = rng.integers(0, 2048), rng.integers(-39, 1119)
        p.halo(x, y, rng.uniform(6, 24), TEAL, rng.uniform(0.09, 0.62))
    return im, p


def luminaria(g, lum=1.42):
    g.reset()
    g.vign = 0.03
    g.backbright = 1.38
    g.grid = 0.0
    g.lum = lum


def roteador(g, p, x, y, span, angle=-19):
    luminaria(g, 1.34)
    g.only("UDR")
    g.cam((0, 0, 91), span, 17, 15, x, y, angle, 82, 0.0)
    g.glow("UDR/aro", "0e8bff", 4.87)
    camada(g, p, "0794ff")
    for theta in np.linspace(-1.07, 1.01, 33):
        pt = g.proj((51.7 * sin(theta), -51.7 * cos(theta), 175.57))
        p.halo(*pt, 55, "56cfff", 0.083)


def placa(g, p, x, y, span, az, el, rot, fil=GOLD):
    luminaria(g, 1.47)
    g.hide("/chicote")
    g.cam((-3.7, 1, 7.6), span, az, el, x, y, rot, 73, 0.012)
    g.glow("T1/faixa", LEMON, 0.16)
    g.glow("J3 XJ2", WHITE, 0.21)
    return camada(g, p, fil)


def cartaz(g, op):
    im, p = fundo(g, (1368, 457), "31e9ff", "0e77ff")
    if op == "A":
        placa(g, p, 0.705, 0.524, 166, -26, 55, 4, "42d9ff")
        p.dark("l", 0.986, 0.449)
        texto(p, "DREAM ROUTER", 76, 186, 94, 902)
        texto(p, "22 V", 85, 515, 261, 716, TEAL, extra=8)
        texto(p, "54 V?", 65, 921, 335, 819, LEMON, extra=10)
        seta(p, (651, 544), (785, 209), (1007, 169), (1215, 348), LEMON, 1.12)
    elif op == "B":
        roteador(g, p, 0.223, 0.52, 386, -12)
        placa(g, p, 0.711, 0.509, 177, 28, 47, -4, "44e2ff")
        p.grad(
            0, 696, 1920, 384, [(0, NAVY, 0), (0.73, NAVY, 0.65), (1, NAVY, 0.92)], True
        )
        seta(p, (574, 262), (711, 93), (908, 104), (1010, 263), LEMON, 1.12)
        texto(p, "DREAM", 66, 971, 188, 666, "ffffff", extra=6)
        texto(p, "ROUTER", 781, 971, 188, 792, LEMON, extra=6)
    elif op in ("C", "D"):
        luminaria(g, 1.33)
        g.only("T1")
        g.hide(FIOS)
        g.bobinas()
        g.hide("T1/isolamento T1/folha T1/N4 T1/N3")
        for name, d in [
            ("faixa", 9.45),
            ("ferrite_superior", 6.31),
            ("base", -4.22),
            ("ferrite_inferior", -5.1),
        ]:
            g.move("T1/" + name, (0, 0, d))
        g.cam((*T1[:2], 10.36), 79, -25, 12, 0.712, 0.469, -19, 74, 0.003)
        g.glow("T1/N2", AQUA, 1.43)
        g.glow("T1/N1", ORANGE, 0.47)
        g.glow("T1/faixa", LEMON, 0.115)
        camada(g, p, "10c7eb")
        p.dark("l", 0.91, 0.412)
        texto(p, "DREAM ROUTER", 77, 209, 98, 855)
        texto(
            p, "4 ESPIRAS" if op == "C" else "4 TURNS", 77, 527, 179, 806, TEAL, extra=5
        )
        texto(p, "54 V?", 72, 909, 308, 877, LEMON, extra=9)
        seta(p, (875, 358), (1014, 234), (1110, 302), (1215, 498), LEMON, 1.03)
    else:
        raise KeyError(op)
    p.finish()
    return Image.fromarray(im).convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prova", action="store_true")
    parser.add_argument("--opcoes", default="ABCD")
    args = parser.parse_args()
    g = Estudio(1280 if args.prova else 3840, 4)
    pasta = WORK / "capas" if args.prova else OUT
    pasta.mkdir(parents=True, exist_ok=True)
    for op in args.opcoes:
        img = cartaz(g, op)
        opname = {"C": "C_pt-BR", "D": "C_en"}.get(op, op) if not args.prova else op
        file = pasta / f"UDR_Capa_{opname}.jpg"
        img.save(file, quality=95, optimize=True, subsampling=0)
        print(file.name, img.size, file.stat().st_size)
        if op == "A" and not args.prova:
            img.resize((1280, 720), Image.Resampling.LANCZOS).save(
                BASE / "capa.jpg", quality=93, optimize=True, subsampling=0
            )


if __name__ == "__main__":
    main()
