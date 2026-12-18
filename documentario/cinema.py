"""Direção de fotografia, cartelas, sobreposições e gráficos do documentário."""

from __future__ import annotations

import json
import re
import sys
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from texto import ANIMA, BASE, FPS, LANG, ROOT, script

sys.path.insert(0, str(ANIMA))
from arte import GRAY, NAVY, WHITE, Tela, arco, bezier, ease, font, pg
from motor import (
    AQUA,
    BLUE,
    GOLD,
    INK,
    ORANGE,
    PECAS,
    PINK,
    RED,
    T1,
    clamp,
    mix,
    smooth,
    xyz,
)

__all__ = [
    "AQUA",
    "BLUE",
    "CONCEPT",
    "DATA",
    "GOLD",
    "GRAY",
    "HAZE",
    "HYP",
    "ICE",
    "INK",
    "LAY",
    "MATH",
    "MICRO",
    "MODEL",
    "NAVY",
    "OBS",
    "ORANGE",
    "PECAS",
    "PINK",
    "RED",
    "SIM",
    "T1",
    "VIOLET",
    "WHITE",
    "Canvas",
    "Grafico",
    "Plano",
    "arco",
    "at",
    "bezier",
    "caption_font",
    "clamp",
    "colorstrip",
    "csvdata",
    "ease",
    "elenco",
    "font",
    "mix",
    "pg",
    "ramp",
    "smooth",
    "travel",
    "window",
    "xyz",
]

ICE = "97dcff"
HAZE = "799cae"
LIME = "c5f483"
VIOLET = "bb9aff"
WARM = "ffb76d"
SKIN = [
    None,
    AQUA,
    ICE,
    GOLD,
    ORANGE,
    ORANGE,
    ORANGE,
    GOLD,
    AQUA,
    RED,
    VIOLET,
    AQUA,
    BLUE,
    BLUE,
    AQUA,
    VIOLET,
    GOLD,
]
TAGS = [
    "",
    "Duas saídas|Two outputs",
    "Fotogrametria|Photogrammetry",
    "Montagem|Assembly",
    "Entrada|AC input",
    "Retificação|Rectification",
    "Flyback",
    "Por dentro de T1|Inside T1",
    "Os três fios|The three leads",
    "Dispersão|Leakage inductance",
    "O diodo D6|Diode D6",
    "Realimentação|Feedback",
    "De 22 a 54 V|From 22 to 54 V",
    "Um ciclo|One cycle",
    "Leitura de corrente|Current sensing",
    "Teste de carga|Load test",
    "O caminho inteiro|The whole journey",
]
MODEL = "Modelo 3D|3D model"
HYP = "Ligação proposta|Proposed connection"
CONCEPT = "Ilustração|Illustration"
SIM = "Simulação|Simulation"
MATH = "Cálculo ideal|Ideal calculation"
OBS = "Fotografia|Photograph"
MICRO = "Microscópio|Microscope"
FILE = "Ficha técnica|Data sheet"
LAY = "Montagem típica|Typical assembly"
VIS = "Evidência visual|Visual evidence"
DATA = ROOT / "revisao09/simulacao"
OE = "042032"


@lru_cache(32)
def csvdata(name):
    path, _sep, fn = name.rpartition("/")
    with (DATA / path / "resultados" / (fn + ".csv")).open(encoding="utf-8-sig") as f:
        cols = f.readline().strip().split(";")
        arr = np.loadtxt(f, delimiter=";")
    return dict(zip(cols, arr.T))


def travel(t):
    x = clamp(t)
    return x * 0.27 + smooth(x) * 0.73


def ramp(start, end, u):
    return smooth((u - start) / (end - start))


def window(a, b, t, fade=0.06):
    return smooth((t - a) / fade) * smooth((b - t) / fade)


def at(pt, r, t):
    return (pt[0] + r * cos(t), pt[1] + r * sin(t))


def colorstrip(p, x, y, w, a, c, tt):
    n = 25
    for i in range(n):
        h = 7 if i % 4 else 15
        p.line(
            x + i * w / (n - 1),
            y,
            x + i * w / (n - 1),
            y + h,
            c,
            1.8,
            (0.35 if i / (n - 1) > tt else 0.95) * a,
        )


@lru_cache(8)
def caption_font(family):
    return font("0", 32, family).getTypeface()


_UNIDADE = re.compile(
    r"(?<![^\W\d_])((?:[fpnµμmkMGT]?(?:A|V|Hz|s|m|F|H|J|W|Ω)|dB|°C))(?!\w)"
)


@lru_cache(1024)
def rotulo(texto):
    """Preserva os símbolos do SI. mV e MV têm sentidos físicos diferentes."""
    return "".join(
        trecho if i % 2 else trecho.upper()
        for i, trecho in enumerate(_UNIDADE.split(texto))
    )


@lru_cache(4096)
def familia_completa(texto, family):
    """Nunca desenhe um quadrado em lugar de um símbolo ausente na família escolhida."""
    for fam in (family, "bold" if family in (700, 800) else "sim"):
        if all(0 not in font(t, 32, fam).textToGlyphs(t) for t in texto.splitlines()):
            return fam
    raise ValueError(f"Não há fonte para todos os caracteres de {texto!r}")


class Canvas(Tela):
    def __init__(self, pic):
        super().__init__(pic)
        self.issues = []

    def txt(
        self,
        s,
        x,
        y,
        sz=42,
        col=WHITE,
        a=1.0,
        family=700,
        align="l",
        maxw=None,
        spacing=1.17,
        shadow=False,
    ):
        if a <= 0.005:
            return 0.0
        if re.search("[↗⇄Ø₁₂₃₄₅₆₇₈₉₀⁻−↕∞Δ≠∫‖⇧½⋅↑↓●≥⏱⌀▼▷]", str(s)):
            family = "bold" if family in (700, 800) else "sim"
        family = familia_completa(str(s), family)
        return super().txt(s, x, y, sz, col, a, family, align, maxw, spacing, shadow)

    def spark(self, x, y, c, a=1, r=6):
        self.halo(x, y, 8.2 * r, c, 0.4 * a)
        self.halo(x, y, 3.1 * r, c, 0.68 * a)
        self.dot(x, y, r, WHITE, a)

    def focusring(self, x, y, r, c, a=1, t=0):
        self.dot(x, y, r, c, a * 0.42, 1.5)
        self.dot(x, y, r - 4, NAVY, a * 0.32, 3)
        for i in range(4):
            a0 = pi / 2 * i - 0.32 + 0.05 * sin(t * 1.8)
            self.trace(arco(x, y, r, r, a0, a0 + 0.64, 19), c, 4.3, a)
        self.dot(
            x, y, r + 12 + (t * 0.77 % 1) * 16, c, a * 0.31 * (1 - t * 0.77 % 1), 2
        )

    def bar(self, x, y, w, t, c, a=1, h=7):
        self.ret(x, y, w, h, WHITE, 0.18 * a, h / 2)
        self.ret(x, y, w * clamp(t), h, c, 0.94 * a, h / 2)
        self.spark(x + w * clamp(t), y + h / 2, c, a, 4.5)

    def arrowline(self, x1, y1, x2, y2, c, a=1, w=3, r=11):
        self.line(x1, y1, x2, y2, c, w, a)
        self.arrow(x2, y2, np.arctan2(y2 - y1, x2 - x1), c, a, r)

    def ruler(self, x1, y1, x2, y2, c, a=1, w=2.6):
        theta = np.arctan2(y2 - y1, x2 - x1)
        self.line(x1, y1, x2, y2, c, w, a)
        for i, (x, y) in enumerate(((x1, y1), (x2, y2))):
            self.line(
                x - 15 * sin(theta),
                y + 15 * cos(theta),
                x + 15 * sin(theta),
                y - 15 * cos(theta),
                c,
                w,
                a,
            )
            self.arrow(
                x + (-1) ** i * 10 * cos(theta),
                y + (-1) ** i * 10 * sin(theta),
                theta + pi * (i + 1),
                c,
                a,
                8,
            )


@lru_cache(1)
def elenco():
    frames = json.loads((BASE / "montagem.json").read_text())["planos"]
    shots = script()
    assert [s["key"] for s in shots] == [f["key"] for f in frames]
    by_ch = {}
    for s in frames:
        by_ch.setdefault(s["ch"], []).append(s)
    for s in frames:
        ch = by_ch[s["ch"]]
        s.update(ci=ch[0]["a"], cf=ch[-1]["b"])
    return frames


class Plano:
    """Cada tomada tem relógio próprio e uma deixa comum às duas locuções."""

    def __init__(self, engine, shot, frame, lang, cache=None):
        self.g = g = engine.reset()
        self.frame = frame
        self.shot = shot
        self.key = self.k = shot["key"]
        self.n = shot["n"]
        self.ch = shot["ch"]
        self.lang = lang
        self.pt = lang == LANG[0]
        self.t = frame / FPS
        self.st = (frame - shot["ci"]) / FPS
        self.left = (shot["cf"] - frame) / FPS
        self.dt = (frame - shot["a"]) / FPS
        self.dur = (shot["b"] - shot["a"]) / FPS
        self.rem = self.dur - self.dt
        self.word = (frame - shot["corte"]) / FPS
        self.u = self.dt / self.dur
        self.q = travel(self.u)
        self.a = ease((self.dt - 0.045) / 0.44) * smooth(self.rem / 0.235)
        self.b = ease((self.word + 0.14) / 0.47) * smooth(self.rem / 0.209)
        self.s = smooth((self.word + 0.31) / 0.67)
        self.col = g.tom = SKIN[self.ch]
        self.source = MODEL
        self.tela = None
        self.header = True
        self.cache = cache
        self.shade = True
        self.overlay = False

    def tr(self, text):
        a = text.split("|")
        return a[0] if self.pt or len(a) == 1 else a[1]

    def fmt(self, v, dec=1):
        num = f"{v:.{dec}f}"
        return num.replace(".", ",") if self.pt else num

    def tx(self, text, *args, **kwargs):
        return self.tela.txt(self.tr(text), *args, **kwargs)

    def cam(
        self,
        target,
        span,
        az=-16,
        el=49,
        x=0.66,
        y=0.46,
        turn=19,
        zoom=0.88,
        tilt=7,
        focus=0.15,
        lens=67,
        roll=0,
        z=None,
        u=None,
    ):
        u = self.q if u is None else u
        self.g.cam(
            xyz(target, z),
            span * mix(1, zoom, u),
            az + turn * (u - 0.5),
            el + tilt * (u - 0.5),
            x,
            y,
            roll,
            lens,
            focus,
        )
        return self.g

    def shine(self, refs, c=None, power=0.63, dim=0.32):
        self.g.glow(
            refs, c or self.col, power * (0.964 + 0.036 * sin(self.t * 2.92)), dim
        )

    def paint(self, source=None):
        if source is not None:
            self.source = source
        if self.tela is None:
            # Compartilha apenas a imagem sem grafismos, produzida pela mesma
            # câmera, para que os dois idiomas tenham o mesmo quadro de fundo.
            if self.cache is None:
                self.pic = self.g.render(self.t)
            else:
                if "base" not in self.cache:
                    self.cache["base"] = self.g.render(self.t).copy()
                self.pic = self.cache["base"].copy()
            self.tela = Canvas(self.pic)
        return self.tela

    def empty(self, source=CONCEPT):
        self.g.show = False
        self.g.center = (0.58, 0.455, 126)
        return self.paint(source)

    def photo(
        self,
        name,
        center=(0.5, 0.5),
        z=1,
        inc=0.12,
        off=(0, 0),
        shade=0.13,
        source=None,
    ):
        if not source:
            if isinstance(name, str) and name.startswith("M"):
                source = self.tr(MICRO) + "  /  " + name
            elif isinstance(name, tuple):
                source = "Filmagem|Footage"
            else:
                source = OBS
        p = self.empty(source)
        xy = np.array(center) + np.array(off) * self.q
        p.photo(name, 0, 0, 1920, 1080, *xy, z + self.q * inc)
        p.ret(0, 0, 1920, 1080, NAVY, shade)
        p.grad(0, 0, 1920, 244, [(0, NAVY, 0.83), (1, NAVY, 0)], True)
        return p

    def screen(
        self, name, x, y, w, h, crop=(0.5, 0.5, 1), tag="", c=None, a=1, angle=0
    ):
        p = self.tela
        c = c or self.col
        p.ret(x - 3, y - 3, w + 6, h + 6, NAVY, 0.77 * a, 20)
        if angle:
            p.c.save()
            p.c.translate(x + w / 2, y + h / 2)
            p.c.rotate(angle)
            p.photo(name, -w / 2, -h / 2, w, h, *crop, a, 16)
            p.c.restore()
        else:
            p.photo(name, x, y, w, h, *crop, a, 16)
        p.ret(x, y, w, h, c, 0.48 * a, 16, 2)
        for i, j in ((0, 0), (1, 1), (0, 1), (1, 0)):
            u, v = x + i * w, y + j * h
            sx, sy = 1 - 2 * i, 1 - 2 * j
            p.trace(
                [
                    (u + sx * 37, v + sy * 10),
                    (u + sx * 10, v + sy * 10),
                    (u + sx * 10, v + sy * 37),
                ],
                c,
                2.5,
                a,
            )
        if tag:
            self.chip(tag, x + 24, y + h - 33, c, a, 24, w - 93)

    def label(
        self, point, label, x, y, c=None, sub="", side=None, z=None, a=None, w=425
    ):
        xy = (
            self.g.point(point, z)
            if isinstance(point, str) or len(point) == 3
            else point
        )
        if not 0 <= xy[0] <= 1920 or not 0 <= xy[1] <= 1080:
            self.tela.issues.append(("alvo", label, int(xy[0]), int(xy[1])))
        self.tela.callout(
            xy,
            self.tr(label),
            x,
            y,
            self.a if a is None else a,
            c or self.col,
            self.tr(sub),
            side or ("l" if x < 960 else "r"),
            self.t,
            w,
        )

    def keyline(
        self, top, title, line="", c=None, sz=84, y=293, w=710, shade=True, a=None, x=95
    ):
        p = self.tela
        k = self.a if a is None else a
        c = c or self.col
        if shade:
            p.dark("l", 0.98, (x + w + 163) / 1920)
        dx = x - (1 - ease(k)) * 33
        p.cap(rotulo(self.tr(top)), dx, y, w, c, k, 27)
        text = self.tr(title)
        self.tx(
            title,
            dx - 4,
            y + sz * 1.28,
            sz,
            WHITE,
            k,
            800,
            maxw=w,
            spacing=1.09,
            shadow=True,
        )
        if line:
            self.tx(
                line,
                dx,
                y + sz * (1.28 + 1.09 * text.count("\n")) + 71,
                37,
                GRAY,
                k,
                600,
                maxw=w,
                spacing=1.33,
            )

    def chip(self, text, x, y, c=None, a=None, sz=28, w=640):
        k = self.a if a is None else a
        p = self.tela
        val = self.tr(text)
        width = min(w, font(val, sz, "mono").measureText(val))
        p.ret(x, y - sz - 11, width + 41, sz + 28, NAVY, 0.88 * k, 9)
        p.txt(val, x + 20, y, sz, c or self.col, k, "mono", maxw=w)

    def title(self, title, top="", x=101, y=202, sz=62, c=None, w=1710):
        if top:
            self.tela.cap(rotulo(self.tr(top)), x, y - 70, w, c or self.col, self.a, 24)
        self.tx(
            title,
            x - 3,
            y + 16 * (1 - self.a),
            sz,
            WHITE,
            self.a,
            800,
            maxw=w,
            shadow=True,
        )

    def index(self, lbl, num, x, y, c=None, a=None, size=96, width=640, extra=""):
        p = self.tela
        k = self.a if a is None else a
        c = c or self.col
        if lbl:
            p.cap(rotulo(self.tr(lbl)), x, y, width, c, k, 26)
        self.tx(
            num,
            x - 4,
            y + 1.25 * size + 16 * (1 - k),
            size,
            WHITE,
            k,
            800,
            maxw=width,
            shadow=True,
        )
        if extra:
            self.tx(extra, x, y + 1.25 * size + 58, 34, c, k, 700, maxw=width)

    def barlist(self, rows, x=97, y=522, w=546, dy=78):
        p = self.tela
        for j, (name, num, c) in enumerate(rows):
            a = min(self.a, ease((self.dt - 0.13 - 0.13 * j) / 0.44))
            v = y + j * dy
            p.line(x, v + 22, x + w, v + 22, WHITE, 1, 0.18 * a)
            self.tx(name, x, v, 30, GRAY, a, 600, maxw=w * 0.51)
            self.tx(num, x + w, v, 33, c, a, 800, "r", w * 0.46)

    def foot(self, top, subtitle, c=None):
        p = self.tela
        p.grad(
            0, 510, 1920, 570, [(0, NAVY, 0), (0.6, NAVY, 0.88), (1, NAVY, 0.98)], True
        )
        p.cap(rotulo(self.tr(top)), 96, 746, 1480, c or self.col, self.a, 26)
        self.tx(subtitle, 93, 822, 51, WHITE, self.a, 800, maxw=1680)

    def path(
        self,
        seq,
        c=None,
        a=None,
        amount=1,
        w=4,
        speed=209,
        rev=False,
        space=87,
        dash=None,
    ):
        pts = [
            self.g.point(k)
            if isinstance(k, str)
            else self.g.proj(k)
            if len(k) == 3
            else k
            for k in seq
        ]
        self.tela.fluxo(
            pts,
            self.t,
            c or self.col,
            self.a if a is None else a,
            w,
            space,
            speed,
            amount,
            dash,
            rev,
        )

    def end(self):
        p = self.tela
        assert p is not None, self.k
        c = self.col
        if self.shade:
            p.grad(
                0,
                825,
                1920,
                255,
                [(0, NAVY, 0), (0.49, NAVY, 0.29), (1, NAVY, 0.76)],
                True,
            )
        if self.header:
            p.grad(
                0,
                0,
                1920,
                150,
                [(0, NAVY, 0.85), (0.64, NAVY, 0.29), (1, NAVY, 0)],
                True,
            )
            p.dot(87, 66, 7, c)
            p.dot(87, 66, 13 + 23 * max(0, 1 - self.st * 0.65), c, 0.83, 1.65)
            p.txt(
                f"{self.ch:02d}  /  " + rotulo(self.tr(TAGS[self.ch])),
                117,
                75,
                25.5,
                WHITE,
                0.965,
                "mono",
                maxw=800,
                shadow=True,
            )
            self.tx(
                rotulo(self.tr(self.source)),
                1830,
                74,
                23.5,
                "d8ebf3",
                0.97,
                "mono",
                "r",
                869,
                shadow=True,
            )
        if self.st < 0.444 and self.ch != 1:
            u = ease(self.st / 0.444)
            x = mix(-164, 2131, u)
            p.trace(
                [(x, 0), (2160, 0), (2160, 1080), (x - 176, 1080)],
                NAVY,
                1,
                1,
                fill=True,
            )
            for off, stroke, alpha in [
                (0, 69, 0.1),
                (0, 18, 0.29),
                (0, 5, 0.98),
                (15, 1.5, 0.67),
            ]:
                p.line(x + off, 0, x - 176 + off, 1080, c, stroke, alpha)
        if self.t < 0.22:
            p.ret(0, 0, 1920, 1080, NAVY, 1 - smooth(self.t / 0.22))
        if self.ch != 16 and self.left < 0.21:
            p.ret(0, 0, 1920, 1080, NAVY, 0.79 * (1 - smooth(self.left / 0.21)))
        if self.ch == 16 and self.left < 1.35:
            p.ret(0, 0, 1920, 1080, NAVY, 1 - smooth(self.left / 1.35))
        p.finish()
        return self.pic


class Grafico:
    """Eixos lineares com trilhas recortadas e cursor em unidades físicas."""

    def __init__(self, f, rect, domain, values):
        self.f = f
        self.p = f.tela
        self.x, self.y, self.w, self.h = rect
        self.lo, self.hi = domain
        self.bot, self.top = values

    def X(self, x):
        return self.x + (np.asarray(x) - self.lo) * self.w / (self.hi - self.lo)

    def Y(self, v):
        return (
            self.y
            + self.h
            - (np.asarray(v) - self.bot) * self.h / (self.top - self.bot)
        )

    def grid(self, yticks, xticks=(), title="", units="", yd=1, xd=0, c=None):
        p, f = self.p, self.f
        a = f.a
        if title:
            f.tx(title, self.x, self.y - 29, 31, c or WHITE, a, 700, maxw=self.w * 0.89)
        for y in yticks:
            v = float(self.Y(y))
            p.line(self.x, v, self.x + self.w, v, WHITE, 1.5, 0.21 * a)
            p.txt(f.fmt(y, yd), self.x - 19, v + 9, 25, GRAY, a, "mono", "r", 115)
        for x in xticks:
            u = float(self.X(x))
            p.line(u, self.y, u, self.y + self.h, WHITE, 1, 0.135 * a)
            p.txt(f.fmt(x, xd), u, self.y + self.h + 38, 24, GRAY, a, "mono", "c", 110)
        p.line(self.x, self.y, self.x, self.y + self.h, GRAY, 1.9, a * 0.52)
        p.line(
            self.x,
            self.y + self.h,
            self.x + self.w,
            self.y + self.h,
            GRAY,
            1.9,
            a * 0.52,
        )
        if units:
            f.tx(
                units,
                self.x + self.w,
                self.y + self.h + 77,
                26,
                GRAY,
                a,
                "mono",
                "r",
                460,
            )
        return self

    def plot(
        self, x, y, c, until=None, alpha=1.0, w=4.4, glow=True, head=True, dash=None
    ):
        a = self.f.a * alpha
        if a < 0.001:
            return
        p = self.p
        if until is None:
            until = self.hi
        if until <= self.lo:
            return
        x, y = np.asarray(x), np.asarray(y)
        lo = max(0, np.searchsorted(x, self.lo) - 1)
        hi = min(len(x), np.searchsorted(x, min(until, self.hi)) + 1)
        if hi <= lo:
            return
        q = np.column_stack((self.X(x[lo:hi]), self.Y(y[lo:hi])))
        if q[-1, 0] > self.X(until):
            q[-1] = self.X(until), self.Y(np.interp(until, x, y))
        import skia

        p.c.save()
        p.c.clipRect(skia.Rect.MakeXYWH(self.x - 3, self.y - 4, self.w + 6, self.h + 8))
        if glow:
            for weight, level in [(5, 0.054), (2.6, 0.107)]:
                p.trace(q, c, w * weight, a * level)
        p.trace(q, c, w, a, dash=dash)
        p.c.restore()
        if head and self.y - 3 < q[-1, 1] < self.y + self.h + 3:
            p.spark(*q[-1], c, a, 6.7)
        return q[-1]

    def marker(self, t, c=WHITE, a=1):
        self.p.line(
            self.X(t),
            self.y,
            self.X(t),
            self.y + self.h,
            c,
            2.3,
            self.f.a * a,
            dash=[8, 8],
        )

    def shade(self, a, b, c, alpha=0.12):
        self.p.ret(
            self.X(a), self.y, self.X(b) - self.X(a), self.h, c, self.f.a * alpha
        )
