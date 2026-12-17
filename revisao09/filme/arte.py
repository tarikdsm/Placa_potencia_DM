"""Desenho vetorial em coordenadas Full HD. Gráficos e destaques animados."""

import math
import re
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import skia as sk
from motor import AQUA, BASE, INK, WORK, clamp, mix, smooth

WHITE = "f4f8f6"
GRAY = "b6cfdd"
SOFT = "81a4b8"
PANEL = "091823"
NAVY = "04101a"
FONTE = {
    500: WORK / "m500.ttf",
    600: WORK / "m600.ttf",
    700: WORK / "m700.ttf",
    800: WORK / "m800.ttf",
    "mono": WORK / "mono.ttf",
    "sim": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
}
RECT = sk.Rect.MakeXYWH
SAMP = sk.SamplingOptions(sk.FilterMode.kLinear, sk.MipmapMode.kNone)


def ease(x):
    t = clamp(x)
    return 1.0 - (1.0 - t) ** 3


def inter(a, b, t):
    return (1.0 - t) * np.float64(a) + t * np.float64(b)


def fadeup(u, d=0.115):
    return smooth(u / d) * smooth((1 - u) / d)


def pts(curve):
    return [sk.Point(float(x), float(y)) for x, y in curve]


@lru_cache(256)
def col(c):
    return int(c, 16)


def rgba(c, a=1):
    return (round(255 * clamp(a)) << 24) | col(c)


@lru_cache(32)
def face(fam):
    return sk.Typeface.MakeFromFile(str(FONTE[fam]))


@lru_cache(512)
def fonte(fam, sz):
    f = sk.Font(face(fam), sz)
    f.setSubpixel(True)
    f.setEdging(sk.Font.Edging.kAntiAlias)
    f.setHinting(sk.FontHinting.kNone)
    f.setLinearMetrics(True)
    return f


def font(s, sz, fam=700):
    return fonte(
        ("bold" if fam in (700, 800) else "sim")
        if re.search("[Ω←→↔≤√≈∆π²·×±]", s)
        and (
            "Ω" in s
            or "→" in s
            or "←" in s
            or "√" in s
            or "≈" in s
            or "∆" in s
            or "π" in s
            or "↔" in s
            or "≤" in s
        )
        else fam,
        round(float(sz), 2),
    )


@lru_cache(8)
def imagem(path):
    pic = sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(path)))
    if not pic:
        raise IOError(path)
    return pic.makeRasterImage()


def caminho(nome):
    if isinstance(nome, (tuple, list)):
        name, t = nome
        k = int((WORK / name / "pronto").read_text())
        return WORK / name / f"{max(0, min(k - 1, int(t * 24))):04d}.jpg"
    if isinstance(nome, Path):
        return nome
    if isinstance(nome, int):
        nome = f"{nome:02d}"
    return WORK / "fotos" / (nome + ".jpg")


@lru_cache(20)
def ler(nome, fabricante=False):
    raiz = BASE.parent / "simulacao"
    if fabricante:
        raiz = raiz / "fabricante"
    f = raiz / "resultados" / (nome + ".csv")
    with f.open() as h:
        fields = h.readline().strip().split(";")
        d = np.loadtxt(h, delimiter=";")
    m = dict(zip(fields, d.T))
    m["t"] = m["tempo_s"] - m["tempo_s"][0]
    return m


def fragment(poly, amount=1.0):
    arr = np.asarray(poly)
    lens = np.linalg.norm(np.diff(arr, axis=0), axis=1)
    c = np.r_[0, np.cumsum(lens)]
    if amount >= 0.99999:
        return arr, c
    lim = clamp(amount) * c[-1]
    i = max(0, min(len(c) - 2, np.searchsorted(c, lim) - 1))
    pt = inter(arr[i], arr[i + 1], (lim - c[i]) / (lens[i] + 0.00000001))
    return np.vstack((arr[: i + 1], pt)), np.r_[c[: i + 1], lim]


def percorre(arr, d, s):
    s = np.mod(s, d[-1]) if d[-1] > 0.01 else 0
    j = np.maximum(0, np.minimum(len(arr) - 2, np.searchsorted(d, s) - 1))
    a = (s - d[j]) / (d[j + 1] - d[j] + 1e-7)
    return arr[j] + (arr[j + 1] - arr[j]) * np.expand_dims(a, -1)


def arco(x, y, r, ri, af=0, bf=2 * pi, count=96):
    t = np.linspace(af, bf, count)
    return np.column_stack((x + r * np.cos(t), y + ri * np.sin(t)))


def bezier(*p, n=80):
    q = np.float64(p)[None, :, :]
    u = np.linspace(0, 1, n)[:, None, None]
    while q.shape[1] > 1:
        q = q[:, 1:] * u + q[:, :-1] * (1 - u)
    return q[:, 0, :]


def formatar(v, dec=1):
    return f"{v:.{dec}f}".replace(".", ",")


def pg(bg, c, t=0.81):
    return "".join(f"{round(mix(a, b, t)):02x}" for a, b in zip(bytes.fromhex(bg), bytes.fromhex(c)))


class Tela:
    def __init__(self, pic):
        h, w = pic.shape[:2]
        info = sk.ImageInfo.Make(w, h, sk.kRGBA_8888_ColorType, sk.kPremul_AlphaType)
        self.surf = sk.Surface.MakeRasterDirect(info, pic, pic.strides[0])
        self.c = self.surf.getCanvas()
        self.scale = w / 1920
        self.c.scale(self.scale, self.scale)
        self.boxes = []

    def ret(self, x, y, w, h, c=INK, a=1, r=0, line=0):
        if w < 0.01 or h < 0.01 or a <= 0:
            return
        brush = sk.Paint(AntiAlias=True, Color=rgba(c, a))
        if line:
            brush.setStyle(sk.Paint.kStroke_Style)
            brush.setStrokeWidth(line)
        self.c.drawRoundRect(RECT(x, y, w, h), r, r, brush)

    def grad(self, x, y, w, h, stops, vert=False):
        pts = ((x, y), (x + (0 if vert else w), y + (h if vert else 0)))
        colors = [rgba(c, a) for f, c, a in stops]
        self.c.drawRect(
            RECT(x, y, w, h),
            sk.Paint(Shader=sk.GradientShader.MakeLinear(pts, colors, [f for f, c, a in stops])),
        )

    def halo(self, x, y, r, col=AQUA, a=0.4):
        if a < 0.002 or r <= 0:
            return
        shader = sk.GradientShader.MakeRadial(
            (x, y), r, [rgba(col, a), rgba(col, a * 0.35), rgba(col, 0)], [0.0, 0.31, 1.0]
        )
        self.c.drawCircle(x, y, r, sk.Paint(Shader=shader, AntiAlias=True))

    def dot(self, x, y, r, col=WHITE, a=1.0, line=0):
        if r <= 0 or a < 0.005:
            return
        p = sk.Paint(Color=rgba(col, a), AntiAlias=True)
        if line:
            p.setStyle(sk.Paint.kStroke_Style)
            p.setStrokeWidth(line)
        self.c.drawCircle(x, y, r, p)

    def trace(self, coords, col=WHITE, w=3, a=1.0, p=1.0, dash=None, close=False, fill=False):
        if a <= 0.001 or len(coords) < 2 or p <= 0.0001:
            return
        if p < 0.99999:
            coords, _ = fragment(coords, p)
        path = sk.Path()
        path.addPoly(pts(coords), close)
        ink = sk.Paint(Color=rgba(col, a), AntiAlias=True)
        if not fill:
            ink.setStrokeWidth(w)
            ink.setStrokeCap(sk.Paint.kRound_Cap)
            ink.setStrokeJoin(sk.Paint.kRound_Join)
            ink.setStyle(sk.Paint.kStroke_Style)
        if dash:
            ink.setPathEffect(sk.DashPathEffect.Make(dash, 0))
        self.c.drawPath(path, ink)

    def line(self, x1, y1, x2, y2, c=WHITE, w=3, a=1.0, p=1.0, dash=None):
        self.trace([(x1, y1), (x2, y2)], c, w, a, p, dash)

    def fluxo(self, coords, t, c=AQUA, a=1, w=4, space=79, speed=164, amount=1.0, dash=None, reverse=False):
        if a < 0.0001 or amount < 0.001:
            return
        points, lens = fragment(coords, amount)
        if lens[-1] < 0.5:
            return
        self.trace(points, c, w * 4, a * 0.095)
        self.trace(points, c, w * 2.1, a * 0.15)
        self.trace(points, c, w, a * 0.9, dash=dash)
        t0 = t * speed * (-1 if reverse else 1)
        n = max(1, round(lens[-1] / space))
        a0 = np.arange(n) * (lens[-1] / n) + t0
        for tail, off in [(2.8, 14), (4.4, 7), (5.1, 0)]:
            qt = percorre(points, lens, a0 + (off if reverse else -off))
            for x, y in qt:
                if off == 0:
                    self.halo(x, y, w * 7, c, 0.47 * a)
                self.dot(x, y, tail * w / 4, WHITE if off == 0 else c, a * (1 - off / 20))

    def txt(
        self, s, x, y, sz=42, col=WHITE, a=1.0, family=700, align="l", maxw=None, spacing=1.17, shadow=False
    ):
        if a <= 0.005:
            return 0.0
        lines = str(s).split("\n")
        mx = 0
        if maxw:
            l = max(font(t, sz, family).measureText(t) for t in lines)
            if l > maxw:
                sz *= maxw / l
        brush = sk.Paint(AntiAlias=True, Color=rgba(col, a))
        for i, t in enumerate(lines):
            f = font(t, sz, family)
            w = f.measureText(t)
            mx = max(mx, w)
            x0 = x - w * {"r": 1, "c": 0.5, "l": 0}[align]
            y0 = y + sz * spacing * i
            if shadow:
                self.c.drawString(
                    t, x0 + 1, y0 + 2, f, sk.Paint(Color=rgba("000509", a * 0.75), AntiAlias=True)
                )
            self.c.drawString(t, x0, y0, f, brush)
            self.boxes.append((t, x0, y0 - sz * 0.8, x0 + w, y0 + sz * 0.22, sz, a))
        return mx

    def photo(self, nome, x, y, w, h, u=0.5, v=0.5, zoom=1.0, a=1.0, r=0, mirror=False):
        if a <= 0.001:
            return
        pic = imagem(caminho(nome))
        iw, ih = pic.width(), pic.height()
        sc = max(w / iw, h / ih) * zoom
        sw = w / sc
        sh = h / sc
        left = max(0, min(iw - sw, iw * u - sw / 2))
        top = max(0, min(ih - sh, ih * v - sh / 2))
        src = RECT(left, top, sw, sh)
        dst = RECT(x, y, w, h)
        self.c.save()
        if r:
            self.c.clipRRect(sk.RRect.MakeRectXY(dst, r, r), doAntiAlias=True)
        if mirror:
            self.c.translate(2 * x + w, 0)
            self.c.scale(-1, 1)
        self.c.drawImageRect(pic, src, dst, SAMP, sk.Paint(Alphaf=clamp(a), AntiAlias=True))
        self.c.restore()

    def arrow(self, x, y, rot=0, col=WHITE, a=1.0, r=10):
        c = cos(rot)
        s = sin(rot)
        self.trace(
            [
                (x + c * r, y + s * r),
                (x - c * r - s * r * 0.79, y - s * r + c * r * 0.79),
                (x - c * r + s * r * 0.79, y - s * r - c * r * 0.79),
            ],
            col,
            a=a,
            fill=True,
            close=True,
        )

    def callout(self, pt, label, x, y, a=1.0, c=AQUA, sub="", side="l", time=0, limit=440):
        if a < 0.005:
            return
        x0, y0 = pt
        if x0 < 0 or x0 > 1920 or y0 < 0 or y0 > 1080:
            return
        width1 = font(label, 34, 800).measureText(label)
        width2 = font(sub, 24, 600).measureText(sub)
        w = min(limit, max(width1, width2)) + 52
        h = 101 if sub else 68
        l = x if side == "l" else x - w
        cx = l if pt[0] < l + w * 0.5 else l + w
        cy = y - h * 0.5
        dist = math.hypot(cx - x0, y - y0)
        sgn = 1 if x0 > cx else -1
        via = cx + sgn * min(74, dist * 0.28)
        path = [(x0, y0), (via, y), (cx, y)]
        self.trace(path, NAVY, 6, 0.45 * a, min(1.0, a * 1.8))
        self.trace(path, c, 2.8, 0.96 * a, min(1.0, a * 1.8))
        self.halo(x0, y0, 32, c, 0.59 * a)
        self.dot(x0, y0, 12, c, a, 2.4)
        self.dot(x0, y0, 5.8, WHITE, a)
        self.dot(x0, y0, 17 + (time * 0.81 % 1) * 24, c, 0.61 * a * (1.0 - time * 0.81 % 1), 1.8)
        self.ret(l, cy, w, h, NAVY, 0.91 * a, 12)
        self.ret(l, cy, w, h, c, 0.54 * a, 12, 1.5)
        self.txt(label, l + 26, cy + (40 if sub else 46), 34, WHITE, a, 800, maxw=limit)
        if sub:
            self.txt(sub, l + 26, cy + 76, 24, c, a, 600, maxw=limit)

    def cap(self, t, x, y, limit=730, c=AQUA, a=1.0, sz=27):
        self.line(x, y - 8, x + 36, y - 8, c, 4, a)
        self.txt(t, x + 54, y, sz, c, a, "mono", maxw=limit - 54)

    def dark(self, side="l", amount=0.95, end=0.55):
        w = 1920 * end
        stops = [(0.0, NAVY, amount), (0.65, NAVY, amount * 0.88), (1.0, NAVY, 0.0)]
        if side == "r":
            stops = [(1.0 - k, c, a) for k, c, a in stops[::-1]]
        self.grad(0 if side == "l" else 1920 - w, 0, w, 1080, stops)

    def title(self, top, title, sub="", c=AQUA, a=1, x=105, y=260, sz=84, w=755, shade=True):
        if shade:
            self.dark("l", 0.98, (x + w + 136) / 1920)
        k = a
        x = x - (1 - ease(k)) * 40
        if top:
            self.cap(top.upper(), x, y, w, c, k)
        y += sz * 1.23
        self.txt(title, x, y, sz, WHITE, k, 800, maxw=w, spacing=1.07)
        if sub:
            self.txt(sub, x, y + title.count("\n") * sz * 1.07 + 71, 35, GRAY, k, 600, maxw=w, spacing=1.37)

    def campo(self, x, y, w, h, a=1.0, c=AQUA):
        self.ret(x, y, w, h, PANEL, 0.89 * a, 20)
        self.ret(x, y, w, h, c, 0.25 * a, 20, 1.4)
        self.line(x + 28, y, x + 108, y, c, 4, a)

    def finish(self):
        self.surf.flushAndSubmit()
