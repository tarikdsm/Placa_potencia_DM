"""Relógio dos planos e ferramentas comuns de direção e animação."""

import json
from bisect import bisect_right
from collections import defaultdict
from math import pi, sin

import numpy as np
from arte import GRAY, NAVY, WHITE, Tela, ease, font, inter
from motor import AQUA, BASE, BLUE, GOLD, INK, ORANGE, clamp, mix, smooth, xyz

DADOS = json.loads((BASE / "tempos.json").read_text())
FPS = DADOS["fps"]
TOTAL = DADOS["total"]
FILME = DADOS["planos"]
CAPS = defaultdict(list)
for i, shot in enumerate(FILME):
    shot["i"] = i
    CAPS[shot["cap"]].append(shot)
for chap, v in CAPS.items():
    for x in v:
        i = x["i"]
        a = b = i
        while a > 0 and FILME[a - 1]["cena"] == x["cena"]:
            a -= 1
        while b + 1 < len(FILME) and FILME[b + 1]["cena"] == x["cena"]:
            b += 1
        x.update(a=FILME[a]["inicio"], b=FILME[b]["fim"], piece=i - a, ce=v[-1]["fim"], ci=v[0]["inicio"])
STARTS = [q["inicio"] for q in FILME]
SKIN = [None, GOLD, BLUE, ORANGE, ORANGE, ORANGE, GOLD, AQUA, ORANGE, AQUA, BLUE, AQUA, BLUE, GOLD]
short = [
    "",
    "O terceiro fio",
    "Duas faces",
    "Filtro de entrada",
    "Retificação",
    "O flyback",
    "Dentro de T1",
    "Os três fios de T1",
    "Dispersão",
    "Realimentação",
    "Elevação",
    "Leitura de corrente",
    "O teste de carga",
    "Reconstrução",
]


def pcm(q):
    h, m, s = q.replace(",", ".").split(":")
    return 3600 * int(h) + 60 * int(m) + float(s)


subs = [t.split("\n") for t in (BASE / "Por_dentro_da_fonte.pt-BR.srt").read_text().strip().split("\n\n")]
LEG = [(pcm(a), pcm(b), "\n".join(txt)) for n, k, *txt in subs for a, b in [k.split(" --> ")]]
ST = [a for a, b, t in LEG]


def legenda(p, t):
    i = bisect_right(ST, t) - 1
    if i < 0:
        return
    a, b, text = LEG[i]
    if t >= b:
        return
    f = 600
    sz = 43.0
    y = 944 if "\n" in text else 993
    for i, line in enumerate(text.split("\n")):
        h = font(line, sz, f)
        w = h.measureText(line)
        p.ret(960 - w * 0.5 - 23, y - 43, w + 46, 57, "030b13", 0.88, 8)
        p.txt(line, 960, y, sz, WHITE, 1.0, f, "c", shadow=True)
        y += 59


class Plano:
    def __init__(self, g, frame):
        self.g = g.reset()
        self.frame = frame
        item = FILME[bisect_right(STARTS, frame) - 1]
        self.item = item
        self.num = item["num"]
        self.cap = item["cap"]
        self.col = SKIN[self.cap]
        self.ref = item["id"]
        self.t = frame / FPS
        self.cena = item["cena"]
        self.dt = (frame - item["inicio"]) / FPS
        self.dur = (item["fim"] - item["inicio"]) / FPS
        self.u = clamp(self.dt / self.dur)
        self.G = (item["b"] - item["a"]) / FPS
        self.gtime = (frame - item["a"]) / FPS
        self.phase = clamp(self.gtime / self.G)
        self.st = (frame - item["ci"]) / FPS
        self.ate = (item["ce"] - frame) / FPS
        self.parte = item["piece"]
        self.palavra = (frame - item["marcas"][1]) / FPS if len(item["marcas"]) > 1 else self.dt
        self.a = ease(self.dt / 0.47) * smooth((self.dur - self.dt) / 0.23)
        self.b = ease(self.gtime / 0.60) * smooth((self.G - self.gtime) / 0.23)
        self.e = ease((self.palavra + 0.25) / 0.57) * smooth((self.dur - self.dt) / 0.19)
        self.s = smooth((self.palavra + 0.38) / 0.76)
        self.x = clamp(self.phase + 0.012 * sin(pi * self.phase * 2))
        self.i = self.u * 0.42 + smooth(self.u) * 0.58
        self.q = self.x * 0.50 + smooth(self.x) * 0.50
        self.tela = None
        self.source = "MODELO 3D"
        self.header = True

    def cam(
        self,
        target,
        span,
        az=0,
        el=63,
        x=0.62,
        y=0.45,
        turn=11,
        zoom=0.89,
        tilt=3,
        focus=0.04,
        lens=60,
        roll=0,
        z=None,
        alone=False,
    ):
        u = self.i if alone else self.q
        center = xyz(target, z)
        self.g.cam(
            center,
            span * mix(1, zoom, u),
            az + turn * (u - 0.5),
            el + tilt * (u - 0.5),
            x,
            y,
            roll,
            lens,
            focus,
        )

    def shine(self, refs, color=None, power=0.78, dim=0.32):
        self.g.glow(refs, color or self.col, power * (0.96 + 0.06 * sin(3.23 * self.t)), dim)

    def paint(self, source=None):
        if source is not None:
            self.source = source
        if self.tela is not None:
            return self.tela
        self.pic = self.g.render(self.t)
        self.tela = Tela(self.pic)
        return self.tela

    def empty(self, source="ANIMAÇÃO"):
        self.g.show = False
        self.g.center = (0.57, 0.46, 138)
        return self.paint(source)

    def photo(self, im, center=(0.5, 0.5), zoom=1, inc=0.115, off=(0, 0), side="r", stag="", dim=0.13):
        p = self.empty(
            stag
            or (
                "MICROGRAFIA   /   " + im
                if isinstance(im, str) and im.startswith("M")
                else ("FILMAGEM" if isinstance(im, tuple) else "FOTOGRAFIA")
            )
        )
        u, v = inter(center, np.asarray(center) + off, self.q)
        p.photo(im, 0, 0, 1920, 1080, u, v, zoom + self.q * inc)
        p.ret(0, 0, 1920, 1080, NAVY, dim)
        p.grad(0, 0, 1920, 245, [(0, NAVY, 0.88), (1, NAVY, 0)], True)
        if side == "r":
            p.dark("l", 0.96, 0.58)
        if side == "l":
            p.dark("r", 0.96, 0.56)
        return p

    def label(self, ref, txt, x, y, col=None, sub="", side=None, z=None, a=None, w=440):
        point = self.g.point(ref, z)
        self.tela.callout(
            point,
            txt,
            x,
            y,
            a if a is not None else self.a,
            col or self.col,
            sub,
            side or ("l" if x < 960 else "r"),
            self.t,
            w,
        )

    def txt(self, top, main, line="", c=None, sz=85, y=302, w=695, always=False, shade=True):
        self.tela.title(top, main, line, c or self.col, self.b if always else self.a, 99, y, sz, w, shade)

    def chip(self, s, x, y, c=None, a=None, sz=28, mw=620):
        p = self.tela
        am = self.a if a is None else a
        w = min(mw, font(s, sz, "mono").measureText(s))
        p.ret(x, y - 38, w + 45, 58, NAVY, 0.87 * am, 12)
        p.txt(s, x + 22, y, sz, c or self.col, am, "mono", maxw=mw)

    def tag(self, title, sub="", c=None):
        p = self.tela
        p.grad(0, 584, 1920, 400, [(0, NAVY, 0), (1, NAVY, 0.88)], True)
        p.cap(title.upper(), 94, 758, 1270, c or self.col, self.a, 27)
        if sub:
            p.txt(sub, 94, 826, 46, WHITE, self.a, 800, maxw=1450)

    def screen(self, im, x, y, w, h, crop=(0.5, 0.5, 1.0), legend="", c=None, a=None, virar=False):
        p = self.tela
        k = self.a if a is None else a
        c = c or self.col
        p.ret(x - 2, y - 2, w + 4, h + 4, INK, k, 18)
        if virar:
            p.c.save()
            p.c.translate(2 * x + w, 2 * y + h)
            p.c.rotate(180)
        p.photo(im, x, y, w, h, *crop, a=k, r=16)
        if virar:
            p.c.restore()
        p.ret(x, y, w, h, WHITE, 0.32 * k, 16, 1.4)
        for xx, yy, s, t in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]:
            p.trace(
                [(xx + 9 * s, yy + 37 * t), (xx + 9 * s, yy + 10 * t), (xx + 36 * s, yy + 10 * t)],
                c,
                2,
                k * 0.95,
            )
        if legend:
            w1 = min(w - 64, font(legend, 23, "mono").measureText(legend))
            p.ret(x + 26, y + h - 70, w1 + 32, 46, NAVY, 0.89 * k, 8)
            p.txt(legend, x + 42, y + h - 38, 23, WHITE, k, "mono", maxw=w - 64)

    def path(self, coords, c=None, speed=198, p=1.0, a=None, z=0, space=85, w=5, dash=None, rev=False):
        pts = []
        for q in coords:
            if isinstance(q, str):
                pt = self.g.point(q, None if z == 0 else z)
            elif len(q) == 2:
                pt = self.g.proj([q[0] - 50, 37.5 - q[1], z])
            else:
                pt = self.g.proj(q)
            pts.append(pt)
        self.tela.fluxo(pts, self.t, c or self.col, self.b if a is None else a, w, space, speed, p, dash, rev)

    def end(self, cc=False):
        assert self.tela is not None, self.ref
        p = self.tela
        t = self.t
        # O rodapé permanece livre para os dois formatos de legenda.
        p.grad(0, 819, 1920, 261, [(0, NAVY, 0), (0.58, NAVY, 0.33), (1, NAVY, 0.63)], True)
        c = self.col
        if self.header:
            p.grad(0, 0, 1920, 145, [(0, NAVY, 0.68), (1, NAVY, 0)], True)
            p.dot(88, 67, 7, c)
            p.dot(88, 67, 13 + max(0, 1 - self.st * 0.52) * 26, c, 0.8, 1.6)
            top = f"{self.cap:02d}   /   " + short[self.cap].upper()
            p.txt(top, 120, 76, 26, WHITE, 0.92, "mono", maxw=930, shadow=True)
            tag = self.source
            if tag:
                p.txt(tag, 1836, 75, 23, GRAY, 0.98, "mono", "r", 730, shadow=True)
        if self.cap > 1 and self.st < 0.62:
            # Transição horizontal curta, sobreposta ao início de uma nova seção.
            r = ease(self.st / 0.62)
            x = r * 2000
            p.ret(x, 0, 1920, 1080, NAVY, 1)
            p.grad(x - 100, 0, 100, 1080, [(0, c, 0), (1, c, 0.30)])
            p.line(x, 0, x, 1080, c, 4, 0.9)
        if self.cap == 1 and self.st < 0.95:
            p.ret(0, 0, 1920, 1080, NAVY, 1.0 - smooth(self.st / 0.95))
        if self.ate < 0.32 and self.cap != 13:
            p.ret(0, 0, 1920, 1080, NAVY, smooth(1.0 - self.ate / 0.32) * 0.8)
        if self.cap == 13 and self.ate < 1.23:
            p.ret(0, 0, 1920, 1080, NAVY, 1.0 - smooth(self.ate / 1.23))
        if cc:
            legenda(p, t)
        p.finish()
        return self.pic
