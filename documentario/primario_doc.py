"""Do retificador à transferência de energia. Os traços numéricos vêm dos CSV da R09."""

from math import cos, pi, sin

import numpy as np
from cinema import (
    AQUA,
    BLUE,
    GOLD,
    GRAY,
    HAZE,
    HYP,
    ICE,
    MATH,
    MODEL,
    NAVY,
    ORANGE,
    PECAS,
    PINK,
    RED,
    SIM,
    T1,
    WHITE,
    Grafico,
    arco,
    clamp,
    csvdata,
    ease,
    mix,
    pg,
    ramp,
    smooth,
    xyz,
)
from construcao import macrofoto

# isort: split
from grafia import (
    BLK,
    INTERNO,
    WHT,
    YLW,
    capacitancia,
    chave,
    diodo,
    indutor,
    rear,
    resistor,
)
from grafia import TAGS as SAIDAS


def tempo(d, escala=1e6):
    x = d["tempo_s"]
    return (x - x[0]) * escala


def ponte(f):
    p = f.empty("Circuito ideal|Ideal circuit")
    a, q = f.a, f.q
    first = f.k == "parA"
    c = ORANGE if first else BLUE
    f.title(
        "Semiciclo positivo|Positive half cycle"
        if first
        else "Semiciclo negativo|Negative half cycle",
        sz=68,
    )
    # Os dois nós AC são laterais. A carga permanece fixa entre o topo e a base.
    AC = [(891, 530), (1511, 530)]
    plus, minus = (1201, 258), (1201, 802)
    for i, pt in enumerate(AC):
        for pin in [plus, minus]:
            start, end = (pt, pin) if pin == plus else (pin, pt)
            active = (first == (i == 0)) == (pin == plus)
            col = c if active else HAZE
            p.trace([start, end], col, 4, a * (0.85 if active else 0.46))
            if active:
                p.fluxo([start, end], f.t, c, a, 6, 68, 195)
            d = np.subtract(end, start)
            diodo(
                p,
                *np.add(start, d * 0.5),
                np.arctan2(d[1], d[0]),
                38,
                col,
                a * (1 if active else 0.54),
            )
        sign = "+" if first == (i == 0) else "−"
        p.txt("AB"[i], pt[0], pt[1] + 74, 37, GRAY, a, 800, "c")
        p.txt(sign, pt[0], pt[1] - 43, 45, c, a, 800, "c")
    p.fluxo(
        [
            plus,
            (1728, 258),
            (1728, 413),
            *resistor(1728, 413, 234, 5, 24),
            (1728, 802),
            minus,
        ],
        f.t,
        AQUA,
        a,
        5,
        86,
        209,
    )
    p.txt("+", 1201, 228, 50, AQUA, a, 800, "c")
    p.txt("−", 1201, 870, 50, AQUA, a, 800, "c")
    p.arrowline(1810, 448, 1810, 615, AQUA, a, 6, 20)
    f.tx("Carga|Load", 1685, 363, 36, AQUA, a, 700, "r")
    for xy in [*AC, plus, minus]:
        p.dot(*xy, 9, WHITE, a)
    v = Grafico(f, (105, 431, 574, 271), (0, 2), (-1.05, 1.05))
    p.line(105, v.Y(0), 679, v.Y(0), HAZE, 2, a)
    x = np.linspace(0, 2, 320)
    y = np.sin(pi * x)
    v.plot(x, y, HAZE, alpha=0.58, head=False, w=3, glow=False)
    start = 0 if first else 1
    slice_ = x >= start
    v.plot(x[slice_], y[slice_], c, start + q, w=6)
    f.tx("Tensão A − B|Voltage A − B", 105, 381, 37, c, a, 700)
    f.tx(
        "Mesmo sentido na carga|Same load current direction",
        105,
        811,
        34,
        AQUA,
        f.b if not first else 0,
        700,
        maxw=670,
    )


def retificada(f):
    a, _q = f.a, f.q
    p = f.empty(MATH)
    double = f.k == "dobro"
    eq = f.k == "raiz"
    if double:
        f.title("Uma onda, dois picos por ciclo|One wave, two peaks per cycle")
        x = np.linspace(0, 2, 541)
        for j, (y, c) in enumerate([(335, ORANGE), (675, AQUA)]):
            f.index(
                "Entrada|Input" if j == 0 else "Após a ponte|After the bridge",
                ("60 Hz", "120 Hz")[j],
                103,
                y + 17,
                c,
                size=82,
                width=510,
            )
            v = Grafico(
                f,
                (708, y - 54, 1071, 213),
                (0, 2),
                (-1.15, 1.18) if j == 0 else (-0.13, 1.44),
            )
            s = np.sin(2 * pi * x)
            p.line(701, v.Y(0), 1785, v.Y(0), GRAY, 2, a * 0.62)
            v.plot(
                x, np.abs(s) if j else s, c, 0.33 + 1.67 * ramp(0.007, 0.884, f.u), w=5
            )
            for k in range(4):
                u = v.X(0.25 + k * 0.5)
                p.line(u, 264, u, 851, GRAY, 1, a * 0.33, dash=[6, 7])
                if j == 1:
                    b = a * ramp(0.083 + k * 0.19, 0.159 + k * 0.19, f.u)
                    p.txt(str(k + 1), u, v.Y(1) - 24, 33, c, b, 800, "c")
                    p.spark(u, v.Y(1), c, b)
        return
    f.title(
        "Do valor eficaz ao pico|From RMS to peak"
        if eq
        else "O que significam 127 volts?|What does 127 volts mean?"
    )
    v = Grafico(f, (827, 328, 955, 432), (0, 2), (-200, 200)).grid(
        [-180, 0, 180], [0, 1, 2], "V", "Ciclos|Cycles", 0
    )
    x = np.linspace(0, 2, 481)
    y = 127 * np.sqrt(2) * np.sin(2 * pi * x)
    v.plot(x, y, ORANGE, alpha=0.66, head=False)
    v.plot(x, y, ORANGE, 2 * ramp(0, 0.94, f.u), w=5)
    level = 127 * (1 + (np.sqrt(2) - 1) * ramp(0.05, 0.51, f.u)) if eq else 127
    p.line(825, v.Y(level), 1779, v.Y(level), GOLD, 3.2, a, dash=[13, 8])
    f.index(
        "Pico ideal|Ideal peak" if eq else "Valor eficaz|RMS voltage",
        f.fmt(level, 1 if eq else 0) + " V",
        97,
        389,
        GOLD,
        size=109,
        width=601,
    )
    f.tx("127 × √2|127 × √2" if eq else "RMS   /   60 Hz", 102, 638, 48, GRAY, a, "sim")
    if eq:
        for n in (0.25, 1.25):
            p.spark(v.X(n), v.Y(127 * np.sqrt(2)), GOLD, f.b, 9)


def reserva(f):
    a, q = f.a, f.q
    p = f.empty(
        "Simulação   /   127 V   •   60 Hz   •   30 W|Simulation   /   127 V   •   60 Hz   •   30 W"
    )
    if f.k == "ripple":
        f.title("Ondulação do barramento|Bus voltage ripple")
        v = Grafico(f, (732, 328, 1047, 435), (0, 25), (157, 180)).grid(
            [160, 165, 170, 175, 180], [0, 5, 10, 15, 20, 25], "V", "ms", 0
        )
        for i, (name, n, c) in enumerate([("ac68", 68, ORANGE), ("ac127", 101, AQUA)]):
            d = csvdata(name)
            x = tempo(d, 1e3)
            y = d["bus"]
            v.plot(x, y, c, 25 * ease((f.u - 0.188 * i) * 1.64))
            f.index(
                f"{n} µF",
                f.fmt(np.ptp(y), 2) + " Vpp",
                97,
                351 + 267 * i,
                c,
                min(a, ease(f.dt - 0.57 * i)),
                76,
                503,
            )
        return
    d = csvdata("ac127")
    x = tempo(d, 1e3)
    charge = f.k == "pulso"
    f.title(
        "Pulso de recarga|Charging pulse"
        if charge
        else "A reserva entra em ação|The stored charge takes over"
    )
    lo, hi = (3.995, 5.289) if charge else (5.291, 12.325)
    live = mix(lo, hi, q)
    for j, (y, h, limits, key, ticks, c, lbl) in enumerate(
        [
            (
                306,
                213,
                (162, 181),
                "bus",
                [165, 170, 175, 180],
                GOLD,
                "Barramento   /   V|DC bus   /   V",
            ),
            (
                634,
                150,
                (-0.1, 1.83),
                "vponte",
                [0, 1],
                "74c2ff",
                "Corrente na ponte   /   A|Bridge current   /   A",
            ),
        ]
    ):
        v = Grafico(f, (637, y, 1156, h), (1, 18), limits).grid(
            ticks, [] if j == 0 else [2, 6, 10, 14, 18], lbl, "" if j == 0 else "ms", 0
        )
        v.shade(lo, hi, c, 0.125)
        v.plot(x, d[key], c, alpha=0.69, head=False)
        v.marker(live)
        p.spark(v.X(live), v.Y(np.interp(live, x, d[key])), c, a, 8.5)
        f.index(
            "XC1 + XC2" if not j else "XBR1",
            f.fmt(np.interp(live, x, d[key]), 1 if not j else 2)
            + (" A" if j else " V"),
            95,
            y + 14,
            c,
            size=83,
            width=457,
        )


def cap5(f):
    g = f.g
    k, a, _q, u = f.k, f.a, f.q, f.u
    if k == "ponte":
        f.cam(
            (4.87, -23.6, 10.1),
            67,
            -16,
            51,
            0.65,
            0.473,
            turn=49,
            zoom=0.69,
            tilt=32,
            focus=0.21,
        )
        f.shine("XBR1", ORANGE, 0.48, 0.41)
        p = f.paint("Modelo 3D + vídeo 54|3D model + footage 54")
        f.screen(
            ("54", 4.45 + f.dt * 0.97),
            91,
            195,
            595,
            598,
            (0.524, 0.482, 1.13),
            "Perfil   /   54|Side view   /   54",
            a=a,
        )
        f.label("XBR1", "XBR1", 1779, 300, ORANGE, "…406")
    elif k == "pads":
        f.cam(
            (4.5, -22.8, -1.74), 54, -6, -74, 0.511, 0.46, turn=8, tilt=-8, focus=0.21
        )
        g.params[:, 4, 1] = 0.58
        p = f.paint(HYP)
        for s, r, mid, c, y in [
            (4, 2, [(63.51, 56.76), (61.66, 58.61)], BLUE, 653),
            (3, 3, [(63.51, 66.37), (60.83, 63.69)], ORANGE, 278),
        ]:
            f.path(
                [f"XL1.{s}", *((x - 50, 37.5 - v, -1.77) for x, v in mid), f"XBR1.{r}"],
                c,
                a,
                ease(f.u * 2.3),
            )
            f.label(f"XBR1.{r}", "CA|AC", 1644, y, c)
        f.label("XBR1.4", "Negativo|Negative", 172, 213, GRAY, a=f.b)
        f.label("XBR1.1", "Positivo|Positive", 172, 610, GOLD, a=f.b)
        f.foot("XBR1", "Ponte retificadora|Bridge rectifier")
    elif k in ("parA", "parB"):
        ponte(f)
    elif k in ("dobro", "pico", "raiz"):
        retificada(f)
    elif k in ("eletros", "somaC"):
        g.only("XC1 XC2")
        f.cam(
            (-4.6, -14.27, 12.45),
            81,
            87 if k == "eletros" else 123,
            24,
            0.658,
            0.46,
            turn=35,
            tilt=8,
            focus=0.11,
        )
        p = f.paint(
            "Modelo 3D + foto 13|3D model + photo 13" if k == "eletros" else HYP
        )
        if k == "eletros":
            f.screen(
                13,
                100,
                153,
                583,
                629,
                (0.445, 0.571, 1.29),
                "13   /   68 µF   400 V",
                GOLD,
                a,
            )
            f.label(
                "XC1", "68 µF", 1733, 222, GOLD, "XC1   /   Foto 13|XC1   /   Photo 13"
            )
            f.label(
                "XC2", "33 µF", 815, 729, ICE, "XC2   /   Relato|XC2   /   Owner", a=f.b
            )
        else:
            f.keyline(
                "Paralelo proposto|Proposed parallel connection",
                "101 µF",
                "68 µF  +  33 µF",
                GOLD,
                115,
                225,
                650,
                False,
            )
            for y in [559, 763]:
                p.line(115, y, 553, y, WHITE, 3, a)
            for x in (232, 441):
                capacitancia(p, x, 661, 204, ORANGE, a, 38)
                for y in [559, 763]:
                    p.dot(x, y, 7, GOLD, a)
            p.txt("+", 107, 530, 45, GOLD, a, 800)
    elif k in ("pulso", "intervalo", "ripple"):
        reserva(f)
    elif k == "joule":
        f.cam("XC1", 85, 131, 46, 0.706, 0.43, turn=51, zoom=0.82, tilt=25, z=12)
        f.shine("XC1 XC2", ORANGE, 0.31, 0.24)
        p = f.paint(MATH)
        v = 177 * ramp(0.027, 0.711, u)
        f.keyline(
            "101 µF   /   Energia|101 µF   /   Energy",
            f.fmt(0.5 * 101e-6 * v * v, 2) + " J",
            "E  =  ½  C V²",
            GOLD,
            123,
            229,
            672,
        )
        f.tx(f.fmt(v, 0) + " V", 99, 637, 58, GOLD, a, 800)
        p.bar(102, 694, 472, (v / 177) ** 2, GOLD, a, 10)
        f.chip("Risco de choque|Shock hazard", 98, 811, RED, f.b, 31)
    else:
        raise KeyError(k)


def cap6(f):
    g = f.g
    k, a, q, u = f.k, f.a, f.q, f.u
    if k == "continuo":
        f.cam((-12, -8.3, 9), 129, -43, 54, 0.511, 0.479, turn=49, focus=0.14)
        f.shine("XC1 XC2", ORANGE, 0.48, 0.24)
        g.glow("XC3 XC4", AQUA, 0.74)
        p = f.paint(MODEL)
        f.label(
            "XC1", "Alta tensão|High voltage", 1722, 680, ORANGE, "Barramento|DC bus"
        )
        f.label("XC3", "22 V", 137, 276, AQUA, "Saída isolada|Isolated output", a=f.b)
    elif k == "fixo":
        g.only("T1/N1 T1/N3 T1/carretel")
        g.bobinas()
        f.cam(T1, 49, 55, 26, 0.676, 0.455, turn=94, tilt=13, focus=0.11, roll=-11)
        g.glow("T1/N3", ORANGE, 0.16 + 0.64 * q)
        p = f.paint("Modelo simplificado|Simplified model")
        f.keyline(
            "Primário   /   T1|Primary   /   T1",
            "Tensão fixa|Steady voltage",
            "Corrente crescente|Rising current",
            ORANGE,
            80,
            242,
            741,
        )
        v = Grafico(f, (121, 535, 483, 237), (0, 1), (0, 1.3)).grid(
            [], [], "", "Tempo|Time"
        )
        x = np.linspace(0, 1, 135)
        v.plot(x, x + 43 * np.maximum(x - 0.79, 0) ** 2, ORANGE, u)
        p.txt("I", 122, 516, 35, ORANGE, a, 700)
        f.tx("Saturação|Saturation", 373, 566, 28, RED, f.b, 700, "c")
        p.line(503, 553, 503, 769, RED, 2, f.b, dash=[7, 7])
    elif k == "aba":
        f.cam(
            (-30, -19.02, 12.1), 49, 18, 39, 0.629, 0.46, turn=-45, tilt=25, focus=0.13
        )
        f.shine("XQ1", ORANGE, 0.18, 0.47)
        p = f.paint("Modelo 3D + foto 04|3D model + photo 04")
        f.screen(4, 98, 201, 554, 612, (0.31, 0.422, 1.43), "04   /   XQ1")
        f.label(
            (-30.1, -17.48, 18.96), "Aba metálica|Metal tab", 1756, 278, WHITE, "XQ1"
        )
    elif k == "mos":
        macrofoto(
            f,
            [
                (
                    "M14",
                    (0.716, 0.373, 1.4),
                    -39,
                    "…CI70R600",
                    "Candidato   /   HCI70R600|Candidate   /   HCI70R600",
                    ORANGE,
                ),
                (
                    "M13",
                    (0.698, 0.363, 1.43),
                    -62,
                    "…0R600",
                    "MOSFET   /   700 V   ? ",
                    GOLD,
                ),
            ],
            "XQ1   /   Duas vistas|XQ1   /   Two angles",
        )
    elif k == "comando":
        g.only("XQ1")
        f.cam(
            "XQ1", 50, 14, 13, 0.686, 0.454, turn=62, tilt=-14, zoom=0.91, roll=6, z=9.8
        )
        s = ramp(-0.19, 0.49, f.word)
        g.glow("XQ1", ORANGE, 0.12 + 0.32 * s)
        p = f.paint("XQ1   /   Candidato|XQ1   /   Candidate part")
        f.keyline(
            "MOSFET   /   TO-262",
            "Chave|Switch",
            "Porta • Dreno • Fonte|Gate • Drain • Source",
            ORANGE,
            85,
            222,
            688,
            False,
        )
        for h, y, y1 in [("D", 481, 570), ("S", 706, 784)]:
            p.line(472, y, 472, y1, WHITE, 4, a)
            p.txt(h, 518, y + 49, 37, WHITE, a, 800)
        chave(p, 472, 570, s, ORANGE, pi / 2, 136, a)
        p.line(120, 640, 366, 640, ORANGE, 4, a)
        p.line(366, 576, 366, 708, ORANGE, 7, a)
        p.txt("G", 119, 611, 38, ORANGE, a, 800)
        p.txt("VGS", 179, 697, 30, ORANGE, a, "mono")
        if s > 0.38:
            p.fluxo([(472, 480), (472, 784)], f.t, GOLD, a * s, 4, 66, 129)
    elif k == "partida":
        p, xy, sc = rear(f, "b08", 28.99, 67.72, 26.3, 0.588, 0.438, 0.84, shade=0.27)
        f.source = "Foto 08   /   Hipótese|Photo 08   /   Hypothesis"
        for r, x, y, h, c in [
            ("D1", 1736, 438, "A7", ORANGE),
            ("R4", 118, 245, "20 kΩ", GOLD),
            ("D2", 1691, 187, "Vazio|Unpopulated", GRAY),
        ]:
            pos = xy((PECAS[r]["x"], PECAS[r]["y"]))
            p.focusring(*pos, sc * 1.61, c, a, f.t)
            f.label(pos, r, x, y, c, h)
        f.foot("Partida|Startup", "Alimentação de U4?|Power for U4?")
    elif k == "shuntpri":
        f.cam(
            "R20", 24, 27, -63, 0.653, 0.45, turn=-49, tilt=-17, zoom=0.77, focus=0.41
        )
        g.glow("R20", ORANGE, 0.44, 0.44)
        p = f.paint("Função proposta|Proposed function")
        f.keyline(
            "R20    /    R470",
            "0,47 Ω|0.47 Ω",
            "Leitura de corrente|Current sensing",
            ORANGE,
            107,
            243,
            657,
        )
        f.tx("V = R × I", 97, 595, 58, GOLD, f.b, "sim")
        f.chip("1 A   →   470 mV", 97, 726, ICE, f.b, 34)
        f.label("R20", "R20", 1750, 713)
    elif k in ("rampa", "bloqueio", "transferir"):
        flyback(f)
    elif k == "dcm":
        p = f.empty("Ciclo idealizado|Idealized cycle")
        f.title("Condução descontínua|Discontinuous conduction")
        on, off, rest = 5.71, 10.95, 1000 / 65
        for i, (lbl, c) in enumerate(
            [
                ("Corrente no primário|Primary current", ORANGE),
                ("Corrente no secundário|Secondary current", AQUA),
            ]
        ):
            v = Grafico(f, (317, 311 + 288 * i, 1435, 176), (0, rest + 2), (0, 1.18))
            v.grid([], [] if not i else [0, 5, 10, 15], lbl, "" if not i else "µs", c=c)
            v.shade(off, rest, GOLD, 0.14)
            v.marker(on, ORANGE, 0.7)
            v.marker(rest, GOLD, 0.82)
            xx = np.array([0, on, on + 0.0005, off, rest, rest + 2])
            vals = [0, 1, 0, 0, 0, 2 / on] if not i else [0, 0, 1, 0, 0, 0]
            v.plot(xx, vals, c, alpha=0.29, head=False)
            v.plot(xx, vals, c, 1 + (rest + 1) * ramp(0.015, 0.916, u))
            p.txt("0", 287, v.Y(0) + 8, 31, GRAY, a, "mono", "r")
        f.tx(
            "Intervalo sem corrente|Zero-current interval",
            1410,
            270,
            31,
            GOLD,
            f.b,
            700,
            "c",
            503,
        )
    elif k == "energia":
        p = f.empty(MATH)
        f.title("A energia do campo magnético|Energy in the magnetic field")
        f.keyline(
            "Indutância constante|Constant inductance",
            "E = ½ L I²",
            "Pico de corrente|Peak current",
            GOLD,
            85,
            342,
            717,
            False,
        )
        b = ramp(-0.37, 1.18, f.word)
        f.index(
            "Corrente|Current", f.fmt(1 + b, 1) + " ×", 105, 655, ORANGE, a, 69, 451
        )
        v = Grafico(f, (972, 329, 785, 438), (0, 2.25), (0, 4.73)).grid(
            [0, 1, 2, 3, 4], [0, 1, 2], "Energia relativa|Relative energy", "I / I₀", 0
        )
        x = np.linspace(0, 2, 145)
        v.plot(x, x**2, GOLD, alpha=0.4, head=False)
        v.plot(x, x**2, GOLD, (1 + b) * ease(f.dt / 0.97), w=5)
        v.marker(1, ORANGE, 0.51)
        v.marker(2, GOLD, 0.68 * b)
        p.txt("×1", v.X(1) - 7, v.Y(1) - 37, 40, ORANGE, a, 800, "r")
        p.txt("×4", v.X(2) - 39, v.Y(4) - 8, 56, GOLD, f.b, 800, "r")
    elif k == "relogio":
        p = f.empty("Simulação   /   ngspice|Simulation   /   ngspice")
        f.title("Flyback")
        f.keyline(
            "Parâmetro do modelo|Model parameter",
            "65 kHz",
            "15,38 µs por ciclo|15.38 µs per cycle",
            ORANGE,
            113,
            343,
            613,
            False,
        )
        d = csvdata("fly_nominal")
        x = tempo(d)
        for j, (r, limits, yticks, c, head) in enumerate(
            [
                ("gate", [-0.1, 1.14], [0, 1], ORANGE, "Comando lógico|Gate command"),
                (
                    "lmag",
                    [-0.165, 1.46],
                    [0, 1],
                    GOLD,
                    "Corrente de magnetização   /   A|Magnetizing current   /   A",
                ),
            ]
        ):
            v = Grafico(f, (804, 257 + 315 * j, 970, 190), (0, 46.15), limits).grid(
                yticks,
                [] if j == 0 else [0, 10, 20, 30, 40],
                head,
                "" if j == 0 else "µs",
                0,
                c=c,
            )
            v.plot(x, d[r], c, 7 + 39.15 * ease(u * 1.07))
        f.chip(
            "Frequência real desconhecida|Actual frequency unknown",
            91,
            779,
            GRAY,
            f.b,
            28,
        )
    else:
        raise KeyError(k)


def flyback(f):
    p = f.empty("Circuito simplificado|Simplified circuit")
    a = f.a
    k = f.k
    off = k == "transferir"
    phase = ramp(0.028, 0.26, f.u)
    state = 1 - phase if off else phase if k == "rampa" else 1.0
    c1, c2 = ORANGE, AQUA
    ca = pg(HAZE, c1, state)
    cb = pg(HAZE, c2, 1 - state)
    # Referências de fase na extremidade da chave e na saída positiva de T1.
    f.title(
        {
            "rampa": "01   /   Armazenar|01   /   Store",
            "bloqueio": "01   /   Sustentar a carga|01   /   Supply the load",
            "transferir": "02   /   Transferir|02   /   Transfer",
        }[k]
    )
    pt1 = [(205, 344), (687, 344), *indutor(687, 344, 258, 7, pi / 2, -1), (687, 644)]
    pt2 = [(687, 774), (687, 815), (205, 815)]
    for e in (pt1, pt2):
        p.trace(e, ca, 4, a)
        p.fluxo(e, f.t, c1, a * state, 4, 76, 146 + f.u * 131)
    p.line(205, 344, 205, 528, ca, 4, a)
    p.line(205, 628, 205, 815, ca, 4, a)
    p.dot(205, 578, 50, ca, a, 4)
    for s, y in [("+", 569), ("−", 615)]:
        p.txt(s, 205, y, 40, ca, a, 700, "c")
    f.tx("CC|DC", 104, 593, 37, WHITE, a, 700, "c")
    chave(p, 687, 644, state, ca, pi / 2, 130, a)
    f.tx("XQ1", 620, 728, 33, ca, a, "mono", "r")
    for x in (805, 830):
        p.line(x, 326, x, 625, WHITE, 6, a * 0.76)
    p.txt("T1", 819, 295, 30, WHITE, a, "mono", "c")
    if k == "rampa":
        v = Grafico(f, (300, 485, 244, 137), (0, 1.03), (0, 1.07)).grid(
            [], [], "I", c=c1
        )
        v.plot([0, 1], [0, 1], c1, f.q, w=5)
    e = [
        (1701, 815),
        (948, 815),
        (948, 602),
        *indutor(948, 602, 258, 4, -pi / 2, -1),
        (1701, 344),
    ]
    p.trace(e, cb, 4, a)
    p.fluxo(e, f.t, c2, a * (1 - state), 5, 69, 177)
    for pt in ((740, 608), (901, 343)):
        p.dot(*pt, 10, GOLD, a)
    p.dot(1307, 344, 7, AQUA, a)
    p.dot(1307, 815, 7, AQUA, a)
    capacitancia(p, 1307, 579.5, 471, AQUA, a, 55)
    p.fluxo(
        [(1701, 344), (1701, 457), *resistor(1701, 457, 240, 5, 24), (1701, 815)],
        f.t,
        c2,
        a,
        5,
        77,
        157,
    )
    if state:
        for e in (
            [(1307, 562), (1307, 344), (1701, 344)],
            [(1701, 815), (1307, 815), (1307, 597)],
        ):
            p.fluxo(e, f.t, c2, state * a, 4.2, 73, 122)
    if not state:
        for e in ([(1307, 344), (1307, 562)], [(1307, 597), (1307, 815)]):
            p.fluxo(e, f.t, c2, a, 4.3, 75, 148)
    f.tx("Carga|Load", 1701, 303, 35, AQUA, a, 700, "c")
    diodo(p, 1125, 815, pi, 36, cb, a)
    p.txt("D6", 1125, 740, 32, cb, a, "mono", "c")
    for x, y, sign, c in [
        (560, 409, "+", ca),
        (560, 585, "−", ca),
        (1049, 409, "−", cb),
        (1049, 585, "+", cb),
    ]:
        p.txt(
            sign if state > 0.5 else ("+" if sign == "−" else "−"),
            x,
            y,
            41,
            c,
            a,
            700,
            "c",
        )
    f.tx(
        "Bloqueado|Blocking" if state > 0.5 else "Conduzindo|Conducting",
        1124,
        693,
        31,
        cb,
        a,
        700,
        "c",
        276,
    )
    if k == "rampa":
        p.halo(820, 471, 214, c1, a * f.q * 0.77)
        for j in range(3):
            p.trace(
                arco(819, 471, 62 + 40 * j, 95 + 34 * j, 0.15, 6.1),
                c1,
                2.2,
                a * f.q * 0.66,
                dash=[11, 8],
            )
    else:
        p.focusring(1125, 815, 51, cb, a, f.t)
        p.arrowline(
            1390, 505 if off else 654, 1390, 654 if off else 505, c2, f.b, 5, 15
        )
    p.txt("+", 1355, 531, 29, AQUA, a, 700)
    p.txt("22 V", 1516, 590, 40, c2, a, 800, "c")


# A posição dos fios sob a fita é esquemática. A ficha fixa voltas e bitolas.

CAMADAS = [
    (
        "N1",
        "Primário   /   1 de 2|Primary   /   1 of 2",
        16,
        ORANGE,
        6.416,
        3.94,
        13.23,
        "3 → 4",
        2,
        0.4,
    ),
    ("N2", "Secundário|Secondary", 4, AQUA, 7.13, 5.56, 12.46, "A → B", 2, 0.6),
    (
        "N3",
        "Primário   /   2 de 2|Primary   /   2 of 2",
        15,
        GOLD,
        8.331,
        3.94,
        13.23,
        "4 → 5",
        2,
        0.4,
    ),
    ("N4", "Auxiliar|Auxiliary", 3, PINK, 8.83, 6.68, 10.64, "2 → 1", 1, 0.3),
]
FONTE_T1 = (
    "Reconstrução   /   Semitel   •   p. 3|Reconstruction   /   Semitel   •   p. 3"
)


def enrolar(f, j):
    name, title, n, c, r, lo, hi, pins, total, diam = CAMADAS[j]
    g = f.g
    a = f.a
    g.only("T1/carretel " + " ".join("T1/" + e[0] for e in CAMADAS[: j + 1]))
    g.bobinas()
    g.cam(
        T1,
        41 - 4 * f.q,
        5 + 107 * j + 63 * f.q,
        [20, 17, 11, 23][j] + 7 * cos(pi * f.u),
        0.674,
        0.452,
        7 - 9 * f.q,
        70,
        0.061,
    )
    v = clamp(
        (f.dt - (0.77 if j == 1 else 0.21)) / (f.dur - (1.72 if j == 1 else 1.05))
    )
    u = 0.71 * v + 0.29 * smooth(v)
    g.grow("T1/" + name, 0.001 + 0.939 * u)
    f.shine("T1/" + name, c, 0.69, 0.42)
    p = f.paint(FONTE_T1)
    p.cap(name + "   /   " + f.tr(title).upper(), 105, 217, 735, c, a)
    p.txt(f"{int(n * u + 1e-6):02d}", 84, 439, 199, WHITE, a, "mono")
    p.txt("/ " + str(n), 370, 430, 74, c, a, "mono")
    f.tx("espiras|turns", 103, 526, 53, GRAY, a, 700)
    p.bar(104, 585, 476, u, c, a, 8)
    for i in range(n):
        x = 104 + 476 * (i + 1) / n
        p.line(x, 606, x, 624, c, 2.5, a if u * n >= i + 0.997 else 0.22 * a)
    f.barlist(
        [
            ("Terminais|Terminals", pins, c),
            ("Fios|Wires", f"{total} × {f.fmt(diam)} mm", WHITE),
        ],
        x=102,
        y=703,
        w=540,
    )
    theta = 2 * pi * u * n + (pi if j == 1 else 0)
    pt = (T1[0] + r * sin(theta), T1[1] - r * cos(theta), mix(lo, hi, u))
    vec = np.subtract(g.eye, pt)
    vis = smooth((sin(theta) * vec[0] - cos(theta) * vec[1]) / 17)
    if 0 < v < 1:
        p.spark(*g.proj(pt), c, 0.95 * vis, 8)


def separar(g, q):
    g.bobinas()
    for part, d in [
        ("faixa", 40),
        ("ferrite_superior", 22),
        ("isolamento", 13),
        ("folha", 8),
        ("ferrite_inferior", -16),
        ("base", -21),
    ]:
        a = 0 if part == "faixa" else 0.095 if "ferrite" in part else 0.23
        g.move("T1/" + part, (0, 0, d * smooth((q - a) / 0.737)))


def cap7(f):
    g = f.g
    k, a, q, u = f.k, f.a, f.q, f.u
    if k == "fita":
        g.cam(
            xyz("T1", 16.51),
            67 - 27 * q,
            -22 + 24 * q,
            49 + 34 * q,
            0.644,
            0.458,
            4 - 5 * q,
            59,
            0.25,
        )
        p = f.paint("Foto 04 + modelo 3D|Photo 04 + 3D model")
        f.screen(
            4,
            99,
            195,
            599,
            457,
            (0.247, 0.149, 1.85 + 0.21 * q),
            "04   /   T1",
            GOLD,
            a,
        )
        f.tx("ATQ27    455", 97, 764, 63, WHITE, f.b, "mono")
        pt = xyz("T1", 16.53)
        box = g.proj(
            [
                (pt[0] + i, pt[1] + j, pt[2])
                for i, j in [(-9.5, 6), (7.5, 6), (7.5, -2.5), (-9.5, -2.5), (-9.5, 6)]
            ]
        )
        p.trace(box, GOLD, 3.7, a, ease(f.u * 1.92))
    elif k == "semitel":
        g.only("T1")
        g.cam(T1, 96 - 12 * q, -31 + 52 * q, 26 + 11 * q, 0.659, 0.461, -3, 62, 0.09)
        p = f.paint("Modelo 3D   /   Semitel|3D model   /   Semitel")
        f.keyline(
            "Semitel",
            "ATQ27-455",
            "Referência compatível|Matching reference",
            GOLD,
            79,
            226,
            644,
            False,
        )
        f.barlist(
            [
                ("Pinos longos|Long pins", "4", GOLD),
                ("Pino curto|Short pin", "1", ORANGE),
                ("Fios externos|Flying leads", "3", AQUA),
            ],
            x=100,
            y=555,
            w=511,
        )
        f.label(WHT, "A  +  B", 1733, 210, AQUA, a=f.b)
        f.label(YLW, "C", 1773, 777, GOLD, a=f.b)
    elif k == "abrir":
        g.only("T1")
        g.hide(SAIDAS)
        s = smooth(u / 0.72)
        g.cam(
            (*T1[:2], 8.3 + 9.4 * s),
            86 + 121 * s,
            -17 + 49 * q,
            33 - 23 * s,
            0.649,
            0.462,
            9 - 17 * q,
            66,
            0.046,
        )
        separar(g, u)
        p = f.paint("Cores ilustrativas|Illustrative colors")
        f.keyline(
            "ATQ27-455",
            "Dentro de T1|Inside T1",
            "Vista explodida|Exploded view",
            GOLD,
            78,
            234,
            638,
            False,
        )
        f.barlist(
            [
                ("Primário|Primary", "N1 + N3", ORANGE),
                ("Secundário|Secondary", "N2", AQUA),
                ("Auxiliar|Auxiliary", "N4", PINK),
            ],
            x=97,
            y=570,
            w=522,
        )
        if u > 0.53:
            f.label(
                (*T1[:2], 16.5 + 40 * smooth(u / 0.737)),
                "Fita|Tape",
                1767,
                187,
                GOLD,
                a=ramp(0.54, 0.71, u) * a,
            )
            f.label(
                (T1[0] + 11.75, T1[1], 9.5 + 22 * smooth((u - 0.095) / 0.737)),
                "Ferrite",
                1767,
                423,
                GRAY,
                a=ramp(0.59, 0.74, u) * a,
            )
    elif k == "carretel":
        g.only("T1/carretel T1/base")
        g.move("T1/base", (0, 0, -21 * (1 - ramp(0.093, 0.73, u))))
        f.cam(
            T1,
            51,
            45,
            24,
            0.647,
            0.457,
            turn=-145,
            zoom=0.85,
            tilt=-23,
            focus=0.05,
            roll=-9,
        )
        f.shine("T1/carretel", GOLD, 0.21, 0.62)
        p = f.paint(MODEL)
        f.keyline(
            "T1",
            "Carretel|Bobbin",
            "Suporte das bobinas|Winding support",
            GOLD,
            92,
            306,
            639,
            False,
        )
        f.label(
            (T1[0] - 5.43, T1[1] - 1.9, 8.86), "Corpo|Barrel", 1778, 631, GOLD, a=f.b
        )
    elif k in ("n1", "n2", "n3", "n4"):
        enrolar(f, int(k[-1]) - 1)
    elif k == "fios":
        g.only("T1/carretel T1/N1")
        g.bobinas()
        g.cam(
            (T1[0] + 2, T1[1] - 4, 8.5),
            27 - 6.4 * q,
            -8 + 72 * q,
            31 - 15 * q,
            0.661,
            0.461,
            -9,
            72,
            0.22,
        )
        g.glow("T1/N1", ORANGE, 0.37, 0.5)
        p = f.paint(FONTE_T1)
        f.keyline(
            "N1   /   Em paralelo|N1   /   In parallel",
            "2 × 0,4 mm|2 × 0.4 mm",
            "Uma volta, uma espira|One loop, one turn",
            ORANGE,
            79,
            213,
            626,
        )
        for j, x in enumerate((216, 428)):
            p.halo(x, 649, 147, ORANGE, 0.27 * a)
            for r, c in [
                (98, "9d5125"),
                (92, "ffdab2"),
                (88, "c5743a"),
                (81, "ec9c4e"),
            ]:
                p.dot(x, 649, r, c, a)
            p.halo(x - 19, 621, 108, GOLD, 0.61 * a)
            p.txt(str(j + 1), x, 668, 54, NAVY, a, 800, "c")
        p.ruler(124, 805, 308, 805, GOLD, a)
        f.tx("0,4 mm|0.4 mm", 350, 816, 31, WHITE, a, 700)
    elif k == "pino4":
        g.only("T1/base T1/N1 T1/N3 T1/carretel")
        g.cam(
            (-28.1, -13.0, 1.75),
            44 - 4 * q,
            -17 + 28 * q,
            8 + 15 * q,
            0.655,
            0.45,
            0,
            67,
            0.26,
        )
        p = f.paint("Modelo 3D + foto 22|3D model + photo 22")
        f.screen(
            22,
            89,
            211,
            584,
            556,
            (0.389, 0.21, 1.19 + 0.14 * q),
            "22   /   4 soldas|22   /   4 joints",
        )
        for j in range(5):
            pt = (-36.76 + 3.5 * j, -14.02, 1.88 if j == 3 else -2.9)
            x, y = g.proj(pt)
            if 50 < y < 880:
                p.txt(
                    str(j + 1),
                    x,
                    807,
                    34,
                    GOLD if j == 3 else WHITE,
                    a,
                    800,
                    "c",
                    shadow=True,
                )
        f.label(
            (-26.26, -14.02, 2.04),
            "Emenda|Splice",
            1745,
            347,
            GOLD,
            "Pino 4   /   Interno|Pin 4   /   Internal",
            a=f.b,
        )
    elif k == "sanduiche":
        g.only("T1/N1 T1/N2 T1/N3")
        g.bobinas()
        s = sin(pi * q) ** 0.83
        g.cam(T1, 54 + 32 * s, 14 + 74 * q, 23 - 12 * s, 0.657, 0.457, -18, 67, 0.06)
        for j in range(3):
            id = CAMADAS[j][0]
            g.move("T1/" + id, (0, 0, (j - 1) * 12.7 * s))
            g.glow("T1/" + id, CAMADAS[j][3], 0.44 if j != 1 else 0.72)
        p = f.paint(FONTE_T1)
        f.keyline(
            "T1   /   N1 • N2 • N3",
            "Acoplamento|Coupling",
            "Secundário no meio|Secondary in the middle",
            GOLD,
            72,
            210,
            653,
            False,
        )
        f.barlist(
            [
                ("N3   /   Primário|N3   /   Primary", "15", GOLD),
                ("N2   /   Secundário|N2   /   Secondary", "4", AQUA),
                ("N1   /   Primário|N1   /   Primary", "16", ORANGE),
            ],
            x=96,
            y=547,
            w=537,
        )
    elif k in ("razao", "tensao"):
        g.only("T1/N1 T1/N2 T1/N3")
        g.bobinas()
        g.cam(
            T1,
            72 - 7 * q,
            12 + 79 * q + (k == "tensao") * 79,
            21,
            0.66,
            0.46,
            -5 + 12 * q,
            76,
            0.042,
        )
        for tag, z, c in [("T1/N1 T1/N3", 6.4, ORANGE), ("T1/N2", -6.8, AQUA)]:
            g.move(tag, (0, 0, z))
            g.glow(tag, c, 0.49)
        p = f.paint(MATH)
        if k == "razao":
            f.keyline(
                "Razão de espiras|Turns ratio",
                "7,75 : 1|7.75 : 1",
                "31 ÷ 4",
                GOLD,
                114,
                236,
                660,
                False,
                a=f.b,
            )
            f.barlist(
                [
                    ("Primário|Primary", "16 + 15 = 31", ORANGE),
                    ("Secundário|Secondary", "4", AQUA),
                ],
                x=106,
                y=604,
                w=548,
            )
        else:
            f.keyline(
                "Tensões induzidas|Induced voltages",
                "Vp / Vs",
                "31 / 4",
                GOLD,
                110,
                231,
                585,
                False,
            )
            f.tx("Mesmo instante|Same instant", 99, 591, 40, GRAY, a, 600)
            xx = np.array([0, 0.42, 0.421, 0.951, 0.952, 1])
            yy = [1, 1, -0.71, -0.71, 0, 0]
            v = Grafico(f, (105, 653, 493, 143), (0, 1), (-0.85, 1.05))
            p.line(105, v.Y(0), 598, v.Y(0), HAZE, 2, a)
            v.plot(xx, yy, ORANGE, ramp(0, 0.91, u))
            v.plot(xx, np.array(yy) / 7.75, AQUA, ramp(0, 0.91, u))
        f.label((T1[0], T1[1], 16.65), "31", 1773, 315, ORANGE)
        f.label((T1[0], T1[1], 2.34), "4", 1773, 716, AQUA)
    elif k == "aux":
        f.cam(
            (-36.7, -18.04, 3.9),
            68,
            -65,
            39,
            0.643,
            0.436,
            turn=38,
            zoom=0.79,
            tilt=-19,
            focus=0.13,
        )
        f.shine("XC6", PINK, 0.51, 0.39)
        g.glow("T1", PINK, 0.29)
        p = f.paint(SIM)
        f.keyline(
            "N4   /   Auxiliar|N4   /   Auxiliary",
            "16,5 V|16.5 V",
            "Alimentação do controle|Controller supply",
            PINK,
            107,
            233,
            663,
        )
        f.label("XC6", "XC6", 1763, 722, PINK)
        p.line(106, 626, 522, 626, PINK, 4, a)
        diodo(p, 257, 626, 0, 37, PINK, a)
        p.txt("D9", 257, 551, 31, GRAY, a, 700, "c")
        capacitancia(p, 522, 715, 178, PINK, a, 47)
        p.txt("XC6", 429, 728, 30, WHITE, a, 700, "r")
        p.line(106, 804, 522, 804, PINK, 4, a)
    elif k == "testeL":
        g.only("T1")
        g.hide(SAIDAS)
        g.cam(T1, 80 - 11 * q, -51 - 70 * q, 41 - 28 * q, 0.698, 0.453, 8, 65, 0.12)
        g.glow("T1/faixa", GOLD, 0.57)
        p = f.paint("Semitel   /   Ensaio de indutância|Semitel   /   Inductance test")
        f.keyline(
            "Condições de ensaio|Test conditions",
            "100 kHz",
            "1 V RMS",
            GOLD,
            108,
            236,
            653,
            False,
        )
        f.index(
            "Primário   /   3–5|Primary   /   3–5",
            "700 µH ± 10%",
            102,
            621,
            GOLD,
            f.b,
            66,
            621,
        )
    else:
        raise KeyError(k)


def fio_preto(f):
    p = f.empty(
        "Simulação   /   127 V   •   ngspice|Simulation   /   127 V   •   ngspice"
    )
    # Uma janela de um ciclo e as medianas temporais de toda a janela de ensaio.
    d = csvdata("fly_nominal")
    x = tempo(d)
    high = f.k == "pretoAlto"
    a = f.a
    c = BLUE if high else AQUA
    inicio, fim, num, gate = (
        (0, 5.71, 42.8010458, "XQ1 conduz|XQ1 on")
        if high
        else (5.88, 10.92, -0.57856236, "D6 conduz|D6 on")
    )
    f.title("Fio preto em relação a SEC|Black lead relative to SEC")
    f.index(
        gate,
        ("+" if high else "−") + f.fmt(abs(num), 2) + " V",
        95,
        405,
        c,
        size=90,
        width=590,
        extra="Mediana temporal|Time median",
    )
    f.chip("SEC  =  0 V", 96, 750, GRAY, a, 30)
    v = Grafico(f, (823, 303, 954, 464), (0, 15.385), (-7, 77)).grid(
        [0, 20, 40, 60], [0, 3, 6, 9, 12, 15], "B    /    V", "µs", 0, c=ICE
    )
    v.shade(inicio, fim, c, 0.18)
    v.plot(x, d["ret-sw"], c, head=False, w=3.4)
    p.line(v.x, v.Y(0), v.x + v.w, v.Y(0), WHITE, 2.3, a * 0.7, dash=[9, 9])
    v.marker(inicio, c)
    v.marker(fim, c)
    live = mix(inicio + 0.04, fim - 0.07, f.q)
    v.marker(live, WHITE, 0.86)
    p.spark(v.X(live), v.Y(np.interp(live, x, d["ret-sw"])), c, a, 7.8)
    if not high:
        p.ret(1186, 344, 530, 173, NAVY, 0.91 * f.b, 13)
        f.tx("Com D6   /   V|D6 on   /   V", 1208, 385, 27, ICE, f.b, 700)
        z = Grafico(f, (1280, 399, 399, 91), (5.88, 10.92), (-0.817, 0.08))
        p.txt("0", 1248, z.Y(0) + 9, 25, WHITE, f.b, "mono", "r")
        p.txt(
            "−0,8" if f.pt else "−0.8", 1264, z.Y(-0.8) + 8, 24, WHITE, f.b, "mono", "r"
        )
        for v0 in (-0.8, 0):
            p.line(1280, z.Y(v0), 1679, z.Y(v0), WHITE, 1.5, 0.61 * f.b)
        z.plot(x, d["ret-sw"], AQUA, live, alpha=f.b, w=3.8)


def secundario(f, dots=False):
    p = f.empty(
        "Fase proposta|Proposed phasing" if dots else "Trajeto proposto|Proposed path"
    )
    a = f.a
    if dots:
        f.title("Polaridade dos enrolamentos|Winding polarity")
        for x, y, tag in [
            (455, 315, "5"),
            (455, 739, "3"),
            (1022, 315, "A"),
            (1022, 739, "B"),
        ]:
            p.txt(tag, x, y + 12, 39, WHITE, a, 800, "c")
        for x, n, side, c in [(582, 8, -1, ORANGE), (889, 4, 1, AQUA)]:
            p.trace(
                [(x, 315), *indutor(x, 356, 336, n, pi / 2, side), (x, 739)], c, 5, a
            )
        for x in (720, 754):
            p.line(x, 333, x, 719, GRAY, 7, a)
        for x, y in [(638, 724), (838, 329)]:
            p.halo(x, y, 75, GOLD, 0.54 * a)
            p.dot(x, y, 14, GOLD, a)
            p.focusring(x, y, 44, GOLD, a, f.t)
        for x, y, dy in [(314, 385, 272), (1145, 671, -272)]:
            p.arrowline(x, y, x, y + dy, GOLD, a, 4, 18)
        p.line(1313, 558, 1744, 558, GRAY, 4, f.b)
        p.line(1486, 558, 1486, 572, GRAY, 4, f.b)
        for i in range(3):
            p.line(
                1426 + 18 * i, 572 + 18 * i, 1546 - 18 * i, 572 + 18 * i, GRAY, 4, f.b
            )
        f.tx("Referência|Reference", 1306, 395, 40, GRAY, f.b, 700)
        p.txt("SEC   =   0 V", 1308, 498, 53, AQUA, f.b, 800)
        return
    f.title("O pulso de recarga|The charging pulse")
    start = (1356, 760)
    lead = (550, 760)
    out = (550, 312)
    path = [
        start,
        lead,
        (550, 694),
        *indutor(550, 694, 316, 4, -pi / 2, -1),
        out,
        (1356, 312),
    ]
    p.trace(path, GRAY, 4, a * 0.65)
    p.fluxo(path, f.t, AQUA, a, 6, 82, 184, ease(f.u * 0.99))
    capacitancia(p, 1356, 536, 448, ICE, a, 69)
    for x, y in [lead, out, start, (1356, 312)]:
        p.dot(x, y, 8, WHITE, a)
    diodo(p, 957, 760, pi, 44, AQUA, a)
    p.txt("D6", 957, 848, 35, AQUA, a, "mono", "c")
    p.dot(487, 335, 11, GOLD, a)
    p.txt("SEC", 1453, 774, 46, GRAY, a, 700)
    p.txt("+ 22 V", 1453, 328, 50, WHITE, a, 800)
    f.tx("B   /   Preto|B   /   Black", 406, 774, 41, ICE, a, 700, "r")
    f.tx("A   /   Branco|A   /   White", 406, 328, 41, WHITE, a, 700, "r")
    f.tx("4 espiras|4 turns", 375, 545, 38, GRAY, a, 700, "r")
    p.arrowline(1229, 674, 1117, 674, AQUA, a, 4, 16)
    p.arrowline(768, 390, 905, 390, AQUA, f.b, 4, 16)


def cap8(f):
    from grafia import fio

    g = f.g
    k, a, q, _u = f.k, f.a, f.q, f.u
    if k == "tres":
        g.only("T1")
        g.cam(T1, 92 - 7 * q, -44 + 77 * q, 40 - 13 * q, 0.515, 0.482, -6, 65, 0.071)
        f.shine(SAIDAS, WHITE, 0.16, 0.56)
        p = f.paint(MODEL)
        f.label(WHT, "Branco|White", 130, 222, WHITE)
        f.label(BLK, "Preto|Black", 1742, 224, ICE, a=min(a, ease((f.dt - 1.1) / 0.5)))
        f.label(YLW, "?", 1734, 733, GOLD, a=f.b)
    elif k == "soldas":
        p, xy, sc = rear(
            f, "b07", 27.6, 39, 112, 0.535, 0.483, 0.973, (0.62, -0.31), 0.29
        )
        f.source = (
            "Foto 07   /   Relato do proprietário|Photo 07   /   Owner confirmation"
        )
        for r, h, num, x, y, c in [
            ("T1.A", "Branco|White", "S33", 123, 715, WHITE),
            ("T1.B", "Preto|Black", "S32", 1781, 705, ICE),
            ("T1.C", "Amarelo|Yellow", "S24", 1775, 256, GOLD),
        ]:
            p.focusring(*xy(r), sc * 2.77, c, a, f.t)
            f.label(xy(r), h, x, y, c, num)
        p.fluxo(
            [xy("T1.C"), xy((37.04, 57.36)), xy("XC2.2")],
            f.t,
            GOLD,
            f.b,
            4.5,
            48,
            111,
            ease(f.word * 1.01),
        )
        f.label(
            xy("XC2.2"),
            "XC2",
            1713,
            407,
            ORANGE,
            "Retorno primário|Primary return",
            a=f.b,
        )
    elif k == "folha":
        g.only("T1/folha")
        g.cam(T1, 47 - 6 * q, 18 + 49 * q, 23 - 14 * q, 0.62, 0.445, 0, 67, 0.1)
        f.shine("T1/folha", ORANGE, 0.38, 1)
        p = f.paint(FONTE_T1)
        f.keyline(
            "T1   /   C",
            "Cobre|Copper",
            "Folha aberta|Open foil",
            GOLD,
            90,
            258,
            573,
            False,
        )
        angle = np.radians(18 + 49 * q)
        pt = [T1[0] + 9.35 * cos(angle), T1[1] + 9.35 * sin(angle)]
        (x0, y0), (x1, y1) = g.proj([[*pt, z] for z in [5.7, 11.7]])
        for x, y in [(x0, y0), (x1, y1)]:
            p.line(x, y, 1785, y, GOLD, 2.3, a)
        p.ruler(1723, y0, 1723, y1, GOLD, a)
        f.chip("6 mm", 1657, (y0 + y1) / 2 + 8, GOLD, a, 32)
    elif k == "blindagem":
        g.only(INTERNO + " T1/folha T1/T1_YELLOW")
        g.bobinas()
        g.cam(T1, 58 - 4 * q, -27 + 51 * q, 24 + 8 * q, 0.626, 0.444, 0, 63, 0.079)
        g.grow("T1/folha", 0.15 + 0.848 * ease(f.u * 1.3))
        f.shine("T1/folha T1/T1_YELLOW", GOLD, 0.48, 0.56)
        p = f.paint("Função provável|Likely function")
        f.keyline(
            "Acoplamento capacitivo|Capacitive coupling",
            "Blindagem|Shield",
            "Uma única derivação|One connection",
            GOLD,
            73,
            268,
            598,
            False,
        )
        fio(f, "YELLOW", GOLD, a=f.b)
        f.label(YLW, "C", 1771, 765, GOLD, a=f.b)
    elif k == "aberta":
        g.only("T1/folha")
        pt = (T1[0] + 9.28 * sin(0.565), T1[1] - 9.28 * cos(0.565), 9.42)
        f.cam(pt, 29, 31, 21, 0.651, 0.464, turn=28, zoom=0.42, tilt=-15, focus=0.36)
        g.glow("T1/folha", ORANGE, 0.39)
        p = f.paint("Vão ilustrativo|Illustrative gap")
        f.keyline(
            "Folha   /   C|Foil   /   C",
            "Volta aberta|Open turn",
            "Evita uma espira em curto|Prevents a shorted turn",
            GOLD,
            83,
            272,
            670,
        )
        p.focusring(*g.proj(pt), 83 + 23 * q, GOLD, a, f.t)
        f.label(pt, "Abertura|Gap", 1756, 348, GOLD, a=f.b)
    elif k == "par":
        g.only("T1/N2 T1/T1_WHITE T1/T1_BLACK T1/carretel")
        g.cam(
            (-28, 7.6, 11.3),
            68 - 7 * q,
            121 + 66 * q,
            22 + 13 * q,
            0.54,
            0.46,
            7,
            64,
            0.075,
        )
        f.shine("T1/N2", AQUA, 0.62, 0.68)
        g.glow("T1/T1_WHITE", WHITE, 0.23).glow("T1/T1_BLACK", BLUE, 0.16)
        p = f.paint(HYP)
        fio(f, "WHITE", WHITE, a=f.b)
        f.label(WHT, "A   /   Branco|A   /   White", 1735, 553, WHITE, "+ 22 V")
        f.label(BLK, "B   /   Preto|B   /   Black", 149, 303, ICE, "RET_SW")
        f.foot("T1   /   N2", "4 espiras|4 turns")
    elif k == "retorno":
        p, xy, sc = rear(
            f, "b08", 27.4, 24.8, 28.5, 0.57, 0.446, 0.803, (0.09, 0.01), 0.22
        )
        f.source = "Foto 08   /   Cátodo proposto|Photo 08   /   Proposed cathode"
        pts = [xy(q) for q in ("T1.B", (29.85, 21.7), (27.25, 24.3), "D6.3")]
        p.fluxo(pts, f.t, BLUE, a, 5.5, 81, 124, ease(f.u * 1.89))
        f.label(pts[0], "B   /   Preto|B   /   Black", 1712, 790, ICE, "S32")
        f.label(pts[-1], "D6", 144, 291, AQUA, "Aba   /   Cátodo?|Tab   /   Cathode?")
        p.focusring(*pts[-1], sc * 1.24, AQUA, f.b, f.t)
        f.chip("Retificação no retorno?|Return-side rectification?", 94, 794, AQUA, f.b)
    elif k in ("pontos", "volta"):
        secundario(f, k == "pontos")
    elif k in ("pretoAlto", "pretoBaixo"):
        fio_preto(f)
    elif k == "cores":
        f.cam(
            (-26.2, 16.5, 11.4), 54, 165, 46, 0.563, 0.432, turn=-37, zoom=0.8, tilt=19
        )
        f.shine("T1/T1_WHITE T1/T1_BLACK", WHITE, 0.086, 0.42)
        p = f.paint("Modelo 3D   /   127 V simulados|3D model   /   Simulated at 127 V")
        fio(f, "BLACK", BLUE, a=a)
        f.label(WHT, "A   /   Branco|A   /   White", 1737, 546, WHITE, "+ 22 V")
        f.label(BLK, "B   /   Preto|B   /   Black", 144, 283, ICE, "RET_SW")
        f.foot(
            "B   /   RET_SW", "A tensão muda a cada ciclo|Voltage changes every cycle"
        )
    else:
        raise KeyError(k)
