"""Vocabulário gráfico do filme. Unidades de tela em pixels, distâncias 3D em mm."""

import json
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from arte import GRAY, NAVY, SOFT, WHITE, font, formatar
from motor import AQUA, BASE, GOLD, PADS, TEMP, clamp, mix, smooth

ROTA = json.loads((BASE.parent / "dados/roteamento.json").read_text())["tracks"]
RESULT = json.loads((BASE.parent / "simulacao/resultados/resumo.json").read_text())
TAGS = "T1/T1_WHITE T1/T1_BLACK T1/T1_YELLOW"
INTERNO = "T1/carretel T1/N1 T1/N2 T1/N3 T1/N4"
WHT = (-31.7, 17.50, 13.39)
BLK = (-22.33, 17.05, 16.19)
YLW = (-18.0, -16.34, 4.52)


def lev(f, t=0.0, d=0.57):
    return smooth((f.gtime - t) / d) * smooth((f.G - f.gtime) / 0.23)


def sob(f, t=0.0, d=0.52):
    return smooth((f.dt - t) / d) * smooth((f.dur - f.dt) / 0.23)


def gate(t, ini, end, r=0.25):
    return smooth((t - ini) / r) * smooth((end - t) / r)


def pulso(t, step=1.5, offset=0):
    return (t / step + offset) % 1.0


def circle(p, x, y, r, t, c=AQUA, a=1.0, w=4):
    p.halo(x, y, r * 1.6, c, 0.26 * a)
    p.dot(x, y, r, c, a, w)
    p.dot(x, y, r * (1 + t % 1 * 0.47), c, a * (1 - t % 1), w * 0.57)


def indicador(f, label, num, x, y, c=None, a=None, w=574, unidade="", sz=90):
    p = f.tela
    a = f.a if a is None else a
    c = c or f.col
    p.txt(label.upper(), x, y, 24, c, a, "mono", maxw=w)
    tam = p.txt(num, x, y + sz * 1.07, sz, WHITE, a, 800, maxw=w)
    if unidade:
        p.txt(unidade, x + tam + 16, y + sz * 1.07 - 3, sz * 0.51, c, a, 700, maxw=200)


def badge(p, label, x, y, c=WHITE, a=1, sz=28, w=None, centro=False, back=NAVY):
    width = font(label, sz, 700).measureText(label)
    if w:
        width = min(width, w)
    left = x - width / 2 if centro else x
    p.ret(left - 18, y - sz - 8, width + 36, sz + 25, back, 0.93 * a, 10)
    p.txt(label, left, y, sz, c, a, 700, maxw=w)


def lista(f, linhas, x=103, y=590, dy=64, a=None, w=596):
    p = f.tela
    for i, row in enumerate(linhas):
        label, s, c, *out = row
        k = (sob(f, 0.15 + i * 0.19) if a is None else a) * (out[0] if out else 1.0)
        yy = y + i * dy
        p.line(x, yy + 17, x + w, yy + 17, GRAY, 1, 0.24 * k)
        p.dot(x + 6, yy - 10, 5, c, k)
        p.txt(label, x + 24, yy, 26, GRAY, k, 600, maxw=w * 0.52)
        p.txt(s, x + w, yy, 31, c, k, 800, "r", maxw=w * 0.43)


def medidor(p, x, y, w, h, t, c=AQUA, a=1):
    p.ret(x, y, w, h, GRAY, a * 0.18, h / 2)
    p.ret(x, y, w * clamp(t), h, c, a, h / 2)
    p.halo(x + w * t, y + h * 0.5, 21, c, a * 0.56)


def placa(f, ref, span, az=-10, el=60, c=None, glow=0.68, dim=0.40, x=0.64, y=0.46, **kw):
    f.cam(ref, span, az, el, x, y, **kw)
    f.shine(ref, c, glow, dim)
    return f.paint()


def real(f, num, ux, uy, z, dx=0.02, dy=-0.01, inc=0.14, side="r", dim=0.1):
    return f.photo(num, (ux, uy), z, inc, (dx, dy), side, dim=dim)


def rear(f, im, cx, cy, w, x=0.53, y=0.45, zoom=0.9, pan=(0.0, 0.0), shade=0.0):
    """Foto registrada em mm. As coordenadas dos anéis vêm da mesma homografia."""
    p = f.empty("FOTOGRAFIA   /   " + im[1:] + "   •   ALINHADA")
    s = 1920 / (w * mix(1.0, zoom, f.q))
    dx = x * 1920 - (cx + f.q * pan[0]) * s
    dy = y * 1080 - (75 - cy - f.q * pan[1]) * s
    p.photo(im, dx, dy, 100 * s, 75 * s)
    p.ret(0, 0, 1920, 1080, NAVY, shade)
    p.grad(0, 0, 1920, 185, [(0, NAVY, 0.94), (1, NAVY, 0)], True)

    def xy(coord):
        if isinstance(coord, str):
            d = PADS[coord]
            a, b = d["x"], d["y"]
        else:
            a, b = coord
        return np.array([dx + s * a, dy + s * (75 - b)])

    return p, xy, s


def girada(p, nome, x, y, w, h, u, v, zoom, ang, k=1, r=0):
    p.c.save()
    p.c.translate(x + w * 0.5, y + h * 0.5)
    p.c.rotate(ang)
    p.photo(nome, -w * 0.5, -h * 0.5, w, h, u, v, zoom, k, r)
    p.c.restore()


def microscopio(f, titulo, vistas, cor):
    """Compara dois campos originais. O desenho gira em torno do trecho da inscrição."""
    from arte import RECT, sk

    p = f.empty("MICROGRAFIAS   /   DINO-LITE")
    p.cap(titulo.upper(), 96, 173, 1610, cor, f.a, 31)
    for i, (nome, u, v, zoom, angulo, leitura, detalhe) in enumerate(vistas):
        t = sob(f, 0.23 * i, 0.42)
        x, y, w, h = 96 + 889 * i, 228 + 34 * (1 - t), 839, 407
        tamanho = w * zoom * (1 + 0.066 * f.i)
        p.c.save()
        p.c.clipRRect(sk.RRect.MakeRectXY(RECT(x, y, w, h), 18, 18), doAntiAlias=True)
        p.c.translate(x + w / 2, y + h / 2)
        p.c.rotate(angulo)
        # Compensação de exposição dos recortes escuros de XQ1. A fonte permanece intacta.
        if nome in ("M13", "M14"):
            correcao = sk.ColorFilters.Matrix([
                1.68,0,0,0,-0.025, 0,1.68,0,0,-0.025, 0,0,1.68,0,-0.025, 0,0,0,1,0,
            ])
            p.c.saveLayer(None, sk.Paint(ColorFilter=correcao))
        p.photo(nome, -tamanho * u, -0.75 * tamanho * v, tamanho, tamanho * 0.75, a=t)
        if nome in ("M13", "M14"):
            p.c.restore()
        p.c.restore()
        p.ret(x, y, w, h, WHITE, 0.32 * t, 18, 1.3)
        p.ret(x + 18, y + 18, 105, 51, NAVY, 0.89 * t, 10)
        p.txt(nome, x + 70, y + 54, 29, WHITE, t, "mono", "c")
        b = sob(f, 0.30 + i * 0.6, 0.43)
        p.line(x, 669, x + w, 669, cor, 3.2, b, smooth(b))
        p.txt(leitura, x, 744, 56, WHITE, b, 800, maxw=w)
        p.txt(detalhe, x, 805, 32, GRAY, b, 600, maxw=w)


def fio(f, r, c, pct=1, a=None, reverse=False):
    v = coordenadas("T1", "T1_" + r)
    idx = f.g.ids["T1/T1_" + r][0]
    m = f.g.params[idx, :3, :]
    vl = v @ m[:, :3].T + m[:, 3]
    p = f.g.proj(vl[12:51] if r == "YELLOW" else vl[3:52])
    f.tela.fluxo(p, f.t, c, f.a if a is None else a, 3, 134, 160, pct, reverse=reverse)


@lru_cache(5)
def coordenadas(ref, tag):
    groups = json.loads((TEMP / "grupos.json").read_text())
    index = next(i for i, (r, g, m) in enumerate(groups) if r == ref and tag == g)
    with np.load(TEMP / "malhas.npz") as src:
        v = src[f"v{index}"]
    return v[: 56 * 14].reshape(56, 14, 3).mean(axis=1)


def rotas(f, nets, col=AQUA, amount=1, a=1, face="B", ls=False, lim=None):
    p = f.tela
    vias = [
        (w, p1, p2, ev)
        for side, n, w, p1, p2, ev in ROTA
        if n in nets.split() and (not face or face == side) and (not lim or lim(p1, p2))
    ]
    for j, (w, p1, p2, ev) in enumerate(vias):
        p1, p2 = f.g.proj([(x - 50, 37.5 - y, -1.72 if face == "B" else 0.07) for x, y in [p1, p2]])
        b = clamp(amount * len(vias) - j)
        dash = [11, 9] if ls and ev != "foto" else None
        c = col if not dash else GOLD
        p.trace([p1, p2], c, 17, 0.13 * a, b, dash=dash)
        p.trace([p1, p2], c, 5.1, 0.98 * a, b, dash=dash)


def seno(p, x, y, w, h, t, c, a=1.0, count=3, absval=False):
    u = np.linspace(0, 1, 200)
    v = np.sin((count * u - t) * 2 * pi)
    if absval:
        v = np.abs(v)
    pts = np.column_stack([x + u * w, y - h * v])
    p.line(x, y, x + w, y, GRAY, 1.3, 0.36 * a)
    p.trace(pts, c, 11, 0.13 * a)
    p.trace(pts, c, 3.6, a)


class Grafico:
    def __init__(self, p, x, y, w, h, xlim, ylim):
        self.p = p
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.left, self.right = xlim
        self.low, self.high = ylim

    def pos(self, x, y):
        return (
            self.x + (x - self.left) * self.w / (self.right - self.left),
            self.y + self.h * (self.high - y) / (self.high - self.low),
        )

    def eixo(self, lx, ly, xt, yt, a=1.0, sz=24, dec=0, dex=0, title="", col=WHITE):
        p = self.p
        x = self.x
        y = self.y
        w = self.w
        h = self.h
        if title:
            p.txt(title, x, y - 68, 31, col, a, 700, maxw=w)
        for v in yt:
            xx, yy = self.pos(self.left, v)
            p.line(x, yy, x + w, yy, SOFT if v else WHITE, 1.3 if v else 2, (0.25 if v else 0.54) * a)
            p.txt(formatar(v, dec), x - 16, yy + sz * 0.36, sz, GRAY, a, "mono", "r")
        for v in xt:
            xx, yy = self.pos(v, self.low)
            p.line(xx, y, xx, yy, SOFT, 1.2, 0.24 * a)
            p.txt(formatar(v, dex), xx, yy + sz + 12, sz, GRAY, a, "mono", "c")
        p.line(x, y + h, x + w, y + h, GRAY, 2.2, 0.54 * a)
        p.txt(lx, x + w, y + h + sz + 47, sz, GRAY, a, 600, "r")
        p.txt(ly, x, y - 17, sz, GRAY, a, 600)

    def plot(self, t, valor, c=AQUA, a=1, end=None, w=4.3, dash=None, glow=True):
        p = self.p
        t = np.asarray(t)
        valor = np.asarray(valor)
        mask = (t >= self.left - 1e-7) & (t <= self.right + 1e-7)
        if end is not None:
            mask &= t <= end
        if not mask.any():
            return
        xx, yy = self.pos(t[mask], np.clip(valor[mask], self.low, self.high))
        d = np.column_stack((xx, yy))
        if glow:
            p.trace(d, c, w * 4, 0.072 * a)
            p.trace(d, c, w * 1.98, 0.15 * a)
        p.trace(d, c, w, a, dash=dash)
        return d[-1]

    def dot(self, t, v, c=AQUA, a=1, r=7):
        x, y = self.pos(t, v)
        self.p.halo(x, y, 38, c, a * 0.75)
        self.p.dot(x, y, r + 4, c, 0.37 * a)
        self.p.dot(x, y, r, WHITE, a)

    def marca(self, t, c=GRAY, a=1, dash=[9, 10], w=2):
        x, y = self.pos(t, self.high)
        self.p.line(x, y, x, y + self.h, c, w, 0.65 * a, dash=dash)

    def hor(self, v, c=GRAY, a=1, dash=[8, 10]):
        x, y = self.pos(self.left, v)
        self.p.line(x, y, x + self.w, y, c, 2, 0.56 * a, dash=dash)

    def shade(self, t1, t2, c=AQUA, a=0.14):
        x, y = self.pos(max(self.left, t1), self.high)
        x2, y2 = self.pos(min(self.right, t2), self.low)
        self.p.ret(x, y, x2 - x, self.h, c, a)


def grade(f, cor=None, bar=False):
    p = f.tela
    c = cor or f.col
    for j in range(7):
        v = (0.073 * f.t + j / 7) % 1.0
        p.line(0, 120 + v * 720, 1920, 120 + v * 720, c, 1, 0.035 * (sin(pi * v) ** 2))
    if bar:
        p.line(101, 844, 1820, 844, GRAY, 1.5, 0.28 * f.b)
        p.line(101, 844, 1820, 844, c, 3, f.b, f.phase)


def diodo(p, x, y, angle, sz, c, a=1):
    e = np.array([cos(angle), sin(angle)])
    n = np.array([-e[1], e[0]])
    pts = [
        np.array([x, y]) + sz * (e * i + n * j)
        for i, j in [(-0.88, -1), (-0.88, 1), (0.76, 0), (0.76, -1), (0.76, 1)]
    ]
    p.trace(pts[:3], NAVY, a=a, fill=True, close=True)
    p.trace(pts[:3], c, a=0.62 * a, fill=True, close=True)
    p.trace(pts[:3], c, 3, a, close=True)
    p.trace(pts[3:], c, 5, a)


def indutor(x, y, l, n=5, giro=0.0, lado=1):
    result = []
    for j in range(n):
        a = np.linspace(pi, 0.0, 30)
        q = np.stack((l / n * (j + 0.5 + 0.5 * np.cos(a)), -lado * l / n * 0.77 * np.sin(a)), axis=1)
        result.extend(q @ np.array([[cos(giro), sin(giro)], [-sin(giro), cos(giro)]]) + [x, y])
    return np.asarray(result)


def resistor(x, y, h, n=4, r=15):
    return [(x, y)] + [(x + r * (-1) ** i, y + (i + 0.5) * h / (n * 2)) for i in range(2 * n)] + [(x, y + h)]


def capacitancia(p, x, y, h, c=WHITE, a=1.0, w=42):
    for d in [-1, 1]:
        p.line(x, y + d * 11, x, y + d * h * 0.5, c, 4, a)
        p.line(x - w, y + d * 11, x + w, y + d * 11, c, 6, a)


def chave(p, x, y, t, c, angle=0, h=104, a=1.0):
    v = np.array([cos(angle), sin(angle)])
    ori = np.array([x, y])
    dst = ori + h * v
    phi = angle - (1 - t) * 0.59
    p.line(x, y, x + h * cos(phi), y + h * sin(phi), c, 6, a)
    for x, y in (ori, dst):
        p.dot(x, y, 9, NAVY, a)
        p.dot(x, y, 8, c, a, 4)
        if t > 0.8:
            p.halo(x, y, 25, c, 0.62 * a)
