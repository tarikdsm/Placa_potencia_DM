"""Valores obtidos no ensaio nominal da R09. O eixo horizontal é comum às duas saídas."""

import json
from functools import lru_cache
from math import pi, sin

import numpy as np
from base import SIM
from cenas import CINZA, CYAN, INK, SKY, WHITE, YELLOW
from cinema import mix, ramp

MINIMOS = json.loads((SIM / "resumo.json").read_text())["chaveamento"]["nominal"]
CSV = np.genfromtxt(SIM / "degrau_nominal.csv", delimiter=";", names=True)
T0 = 1.5
DIF = (MINIMOS["out22"]["tempo_minimo_s"] - MINIMOS["out54"]["tempo_minimo_s"]) * 1000


@lru_cache(2)
def curva(saida):
    nome = "out" + str(saida)
    meta = MINIMOS[nome]
    t = CSV["tempo_s"] * 1000
    y = CSV[nome]
    tmin = meta["tempo_minimo_s"] * 1000
    vmin = meta["min_degrau"]
    j = t.searchsorted(tmin)
    assert abs(t[y.argmin()] - tmin) < 0.05 and 0 <= y.min() - vmin < 0.012
    return np.insert(t, j, tmin), np.insert(y, j, vmin), tmin, vmin


def tracar(p, t):
    # A curva de 54 V abre o plano, depois as duas passam a usar a mesma escala de tempo.
    b = ramp(23.42, 24.11, t)
    c = ramp(26.94, 27.67, t)
    d = ramp(28.91, 31.82, t)
    span = 3 - 0.42 * ramp(26.96, 28.94, t) + 2.82 * d
    # Um cursor mede o intervalo entre vales. O segundo só se fixa ao chegar ao mínimo.
    leitura = ramp(27.20, 29.04, t)

    def varrer(inicio, vale, fim, razao):
        if t < vale:
            return razao * max(0.0, (t - inicio) / (vale - inicio))
        u = min(1.0, (t - vale) / (fim - vale))
        return razao + (1.0 - razao) * u

    inicio = 1.0
    x0, x1 = 107, 904

    def x(u):
        return x0 + (x1 - x0) * (u - inicio) / span

    p.ret(0, 0, 1080, 1920, INK, 0.88)
    p.halo(190, 583, 718, YELLOW, 0.085)
    p.halo(775, 1118, 630, CYAN, 0.119 * b)
    p.txt("SIMULATION", 500, 212, 39, CINZA, 1, "mono", "c", 792)
    title = "54 V" if t < 24 else "22 V" if t < 25.76 else "54 V  ↓   22 V  ↓"
    if c < 1:
        col = YELLOW if t < 24 else CYAN if t < 25.76 else WHITE
        p.txt(
            title,
            500,
            365,
            138 if t < 25.76 else 94,
            col,
            1 - ramp(0.04, 0.50, c),
            800,
            "c",
            830,
        )
    if c > 0.001:
        p.txt("Δt", 205, 345, 90, SKY, ramp(0.5, 0.86, c), 800, "c", 166)
        p.txt(
            f"≈ {DIF * leitura:.2f} ms",
            592,
            351,
            126,
            WHITE,
            ramp(0.5, 0.86, c),
            800,
            "c",
            588,
        )
    # As linhas maiores separam intervalos de 1 ms. As escalas de tensão são independentes.
    ytop = mix(621, 539, b)
    alt = mix(380, 249, b)
    ybottom = mix(1028, 1241, b)
    for tt in np.arange(1, 6.6, 0.5):
        col = WHITE if tt == 1.5 else CINZA
        X = x(tt)
        if X > x1 + 0.01:
            continue
        h = 1 if tt % 1 == 0 else 0.44
        p.line(
            X,
            ytop - 5,
            X,
            ybottom,
            col,
            2.5 if tt == 1.5 else 1.5,
            0.36 if tt == 1.5 else 0.275 * h,
            dash=[9, 9] if tt == 1.5 else None,
        )
        if h == 1:
            p.txt(str(int(tt)), X, ybottom + 47, 34, CINZA, 0.97, "mono", "c")
    p.txt("ms", x1 + 42, ybottom + 47, 31, CINZA, 0.95, "mono", "c")
    p.line(x0, ybottom + 4, x1, ybottom + 4, CINZA, 2, 0.53)
    p.dot(x(T0), ytop - 5, 6, WHITE, 0.9)
    for rail, co, top, high, low, alpha, prog in [
        (
            54,
            YELLOW,
            ytop,
            54.08,
            52.75,
            1,
            varrer(19.94, 21.12, 23.6, (curva(54)[2] - inicio) / 3),
        ),
        (
            22,
            CYAN,
            951,
            22.075,
            21.58,
            b,
            varrer(23.98, 25.47, 26.86, (curva(22)[2] - inicio) / 3),
        ),
    ]:
        if alpha == 0:
            continue
        h = alt if rail == 54 else 265

        def y(v, top=top, h=h, high=high, low=low):
            return top + h * (high - v) / (high - low)

        ts, vs, tmv, vmv = curva(rail)
        pop = ramp(0.0, 0.23, (inicio + span * prog) - tmv)
        left = f"{rail} V"
        if b < 0.49 and rail == 54:
            left = "PoE"
        p.txt(left, x0, top - 48, 58, co, alpha, 800, "l", 237)
        for l in [0, 0.25, 0.5, 0.75, 1]:
            yy = top + h * l
            p.line(x0, yy, x1, yy, CINZA, 1.55, 0.145 * alpha)
        p.line(x0, y(rail), x1, y(rail), co, 2.5, 0.49 * alpha, dash=[12, 9])
        stop = inicio + span * prog
        if prog < 0.002:
            continue
        keep = (ts >= inicio) & (ts < stop)
        xx = np.append(x(ts[keep]), x(stop))
        yy = np.append(y(vs[keep]), y(np.interp(stop, ts, vs)))
        pts = np.column_stack((xx, yy))
        p.trace(
            [*pts, (xx[-1], top + h), (x0, top + h)],
            co,
            1,
            alpha * 0.081,
            close=True,
            fill=True,
        )
        for weight, gain in ((26, 0.052), (14, 0.157), (5.8, 0.99)):
            p.trace(pts, co, weight, alpha * gain)
        p.spark(xx[-1], yy[-1], co, alpha * (1 - prog**12), 8)
        if prog < 1:
            lx = xx[-1]
            a = alpha * (1 - prog**11)
            p.grad(lx - 84, top, 84, h, [(0, co, 0), (1, co, 0.26 * a)])
            p.line(lx, top, lx, top + h, co, 3, 0.65 * a)
            p.spark(lx, yy[-1], co, a, 11)
        if stop >= tmv:
            xx1, yy1 = x(tmv), y(vmv)
            p.line(xx1, yy1, xx1, top, co, 2, 0.53 * alpha, dash=[8, 7])
            p.halo(xx1, yy1, 106, co, 0.41 * alpha)
            p.dot(xx1, yy1, 20 + 3 * sin(t * pi * 2), co, alpha, 3)
            p.spark(xx1, yy1, co, alpha, 10)
            value = f"{vmv:.2f} V"
            p.txt("MIN", 442, top - 54, 34, CINZA, alpha * pop, "mono", "r")
            p.txt(value, x1, top - 42, 91 + 7 * (1 - pop), co, alpha, 800, "r", 436)
        else:
            p.txt(
                f"{np.interp(stop, ts, vs):.2f} V",
                x1,
                top - 42,
                77,
                co,
                alpha,
                800,
                "r",
                443,
            )
    if b < 1:
        p.txt(
            "22 V  ?", 500, 1201, 118, CYAN, (1 - b) * ramp(21.65, 22.22, t), 800, "c"
        )
    if c > 0:
        xa = x(curva(54)[2])
        xb = x(curva(54)[2] + DIF * leitura)
        medindo = c * (1 - ramp(0.96, 1, leitura))
        # A fita de leitura não atravessa os algarismos da linha inferior.
        for teto, piso in [(ytop, 822), (939, 1225)]:
            p.line(xb, teto, xb, piso, SKY, 3, 0.68 * medindo)
            p.grad(
                xb - 64, teto, 64, piso - teto, [(0, SKY, 0), (1, SKY, 0.16 * medindo)]
            )
        p.line(xa, ytop + alt * (54.08 - curva(54)[3]) / 1.33, xa, 810, YELLOW, 3, c)
        p.line(
            xb,
            951 + 265 * (22.075 - curva(22)[3]) / 0.495,
            xb,
            939,
            CYAN,
            3,
            c * ramp(0.89, 1, leitura),
            dash=[9, 6],
        )
        p.line(xb, 810, xb, 827, CYAN, 3, c * ramp(0.88, 1, leitura))
        p.line(xa, 810, xb, 810, WHITE, 4, c)
        p.arrow(xa + 12, 810, pi, WHITE, c * ramp(0.1, 0.26, leitura), 12)
        p.arrow(xb - 12, 810, 0, WHITE, c * ramp(0.1, 0.26, leitura), 12)
        p.dot(xa, 810, 6, YELLOW, c)
        p.dot(xb, 810, 6, CYAN, c)
