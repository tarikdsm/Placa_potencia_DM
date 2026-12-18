"""Chaveamento do elevador, leitura diferencial, ensaio virtual e resposta ao enigma."""

from math import pi

import numpy as np
from abertura import aparelho, camera_ir, exploded
from cinema import (
    AQUA,
    BLUE,
    GOLD,
    GRAY,
    HYP,
    ICE,
    MATH,
    ORANGE,
    PECAS,
    RED,
    SIM,
    T1,
    VIOLET,
    WHITE,
    Grafico,
    csvdata,
    ease,
    mix,
    pg,
    ramp,
    window,
    xyz,
)
from controle_doc import boost, lente
from primario_doc import SAIDAS, tempo

# isort: split
from grafia import RESULT, capacitancia, diodo, indutor, rear, resistor


def capacitor_flutuante(f):
    p = f.empty("Princípio de bootstrap|Bootstrap principle")
    a = f.a
    v = ramp(-0.29, 1.05, f.word)
    f.title("Um capacitor que acompanha o nó SW|A capacitor that follows the SW node")
    col = pg(AQUA, BLUE, v)
    f.index(
        "Nó SW|SW node",
        "Alto|High" if v > 0.5 else "Baixo|Low",
        101,
        333,
        col,
        a,
        98,
        517,
    )
    f.tx("Tensão do capacitor|Capacitor voltage", 103, 628, 37, GRAY, a, 600)
    p.txt("VBST − VSW", 98, 715, 51, WHITE, a, "bold")
    y = 750 - 276 * v
    p.line(835, 311, 835, 820, GRAY, 2, 0.65 * a)
    p.arrow(835, 311, -pi / 2, GRAY, a, 11)
    f.tx("Potencial|Potential", 790, 275, 29, WHITE, a, 700)
    for h, lab, c in ((y - 168, "BST", GOLD), (y, "SW", col)):
        p.line(1017, h, 1639, h, c, 4.3, a)
        p.txt(lab, 1681, h + 11, 36, c, a, "mono")
        p.spark(1017, h, c, a, 7)
    capacitancia(p, 1339, y - 84, 168, WHITE, a, 45)
    p.ruler(1555, y - 168, 1555, y, GRAY, a)
    p.txt("+", 1413, y - 108, 32, GOLD, a, 800)
    p.txt("−", 1413, y - 47, 32, WHITE, a, 800)
    if v < 0.998:
        b = a * (1 - v)
        p.fluxo(
            [(870, y - 168), (1339, y - 168), (1339, y - 104)],
            f.t,
            GOLD,
            b,
            3.3,
            88,
            145,
        )
        diodo(p, 951, y - 168, 0, 28, GOLD, b)
        p.txt("PD16", 950, y - 232, 29, WHITE, b, "mono", "c")
    f.tx(
        "Tensão relativa mantida|Relative voltage maintained",
        1038,
        830,
        33,
        ICE,
        f.b,
        700,
        maxw=712,
    )


def volt_segundo(f):
    p = f.empty("Cálculo ideal   /   CCM|Ideal calculation   /   CCM")
    a, k = f.a, f.k
    D = 1 - 22 / 54
    xlim = 1.0
    v = Grafico(f, (270, 333, 1462, 425), (0, xlim), (-37.0, 27.0))
    title = {
        "voltseg": "Tensão no indutor XL2|Voltage across XL2",
        "areas": "Equilíbrio de volt-segundo|Volt-second balance",
        "duty": "Quanto tempo a chave fica ligada?|How long is the switch on?",
    }[k]
    f.title(title)
    v.grid([-32, 0, 22], [], "V", "", 0)
    x0, x1, x2 = v.x, v.X(D), v.x + v.w
    y0 = v.Y(0.0)
    v.marker(D)
    p.line(x0, y0, x2, y0, GRAY, 2.5, a)
    p.txt("0", x0, 808, 28, GRAY, a, "mono", "c")
    p.txt("D × T", x1, 808, 31, GOLD, a, "mono", "c")
    p.txt("T", x2, 808, 28, GRAY, a, "mono", "c")
    if k == "duty":
        p.ruler(x0, 311, x1, 311, AQUA, a)
        f.tx(
            "PQ17   /   Ligada|PQ17   /   On", (x0 + x1) / 2, 293, 32, AQUA, a, 700, "c"
        )
    for j, (l, r, val, c) in enumerate([(x0, x1, 22, AQUA), (x1, x2, -32, BLUE)]):
        y = v.Y(val)
        u = ramp(0.019 + 0.421 * j, 0.441 + 0.413 * j, f.u) if k == "voltseg" else 1
        b = a * (0.15 if k == "duty" and j else 1)
        p.ret(l, min(y0, y), (r - l) * u, abs(y0 - y), c, 0.257 * b)
        p.line(l, y, mix(l, r, u), y, c, 5, b)
        if k == "areas":
            txt = (
                ("+ " if not j else "− ")
                + f.fmt(abs(val) * 4 * (D if not j else 1 - D), 2)
                + " V·µs"
            )
        else:
            txt = "+22 V" if not j else "−32 V"
        p.txt(
            txt,
            (l + r) / 2,
            (y + y0) / 2 + 17,
            45,
            WHITE,
            b * min(1, u * 2.2),
            800,
            "c",
        )
        if j:
            p.line(l, v.Y(22), l, y, c, 4, b * u)
    if k == "areas":
        f.tx("T = 4 µs", 1732, 284, 31, GRAY, a, "mono", "r")
        for i in range(2):
            start, end = (0.016, 0.494) if not i else (0.495, 0.974)
            s = ramp(start, end, f.u)
            if 0 < s < 1:
                x = mix(x0, x1, s) if not i else mix(x1, x2, s)
                p.spark(x, v.Y(22 if not i else -32), AQUA if not i else BLUE, a, 8)


def cap13(f):
    g = f.g
    k, a, _q, u = f.k, f.a, f.q, f.u
    if k == "pausa":
        p = f.empty("Modelo de controle   /   ngspice|Control model   /   ngspice")
        f.title("Tempo morto|Dead time")
        d = csvdata("pausa")
        x = tempo(d, 1e9)
        t1, t2 = [
            (x[np.where(np.diff(d[key] > 0.5))[0][0]] + 0.5) for key in ("glo", "ghi")
        ]
        f.index(
            "Neste ciclo|This cycle",
            f.fmt(t2 - t1, 0) + " ns",
            97,
            376,
            GOLD,
            f.b,
            109,
            438,
            "Sem sobreposição|No overlap",
        )
        for j, (name, c, ref) in enumerate(
            [("glo", AQUA, "PQ17"), ("ghi", BLUE, "PQ16")]
        ):
            v = Grafico(
                f, (688, 295 + 285 * j, 1082, 187), (70, 270), (-0.08, 1.15)
            ).grid([0, 1], [] if not j else [80, 120, 160, 200, 240], ref, "ns", 0, c=c)
            v.shade(t1, t2, GOLD, 0.18)
            for t in (t1, t2):
                v.marker(t, GOLD)
            v.plot(x, d[name], c, mix(70, 270, ease(f.u * 1.11)), w=5.2)
        p.ruler(v.X(t1), 225, v.X(t2), 225, GOLD, f.b)
    elif k == "curto":
        boost(f)
    elif k == "bootstrap":
        f.cam(
            (7.64, 26.51, -2.01),
            24,
            -13,
            -67,
            0.647,
            0.458,
            turn=-46,
            zoom=0.719,
            tilt=-16,
            focus=0.22,
        )
        f.shine("PC98 PD16", BLUE, 0.61, 0.37)
        g.glow("PU1", AQUA, 0.26)
        p = f.paint(HYP)
        f.keyline(
            "PQ16   /   HO",
            "Bootstrap",
            "Comando da chave superior|High-side gate drive",
            BLUE,
            83,
            251,
            688,
        )
        f.label("PC98", "PC98", 1771, 274, GOLD, "BST – SW")
        f.label("PD16", "PD16", 1682, 756, BLUE, "Diodo|Diode", a=f.b)
    elif k == "flutua":
        capacitor_flutuante(f)
    elif k in ("duty", "voltseg", "areas"):
        volt_segundo(f)
    elif k == "percentual":
        p = f.empty(MATH)
        D = 1 - 22 / 54
        f.title("Razão cíclica|Duty cycle")
        p.txt("D  =  1  −", 111, 486, 70, WHITE, a, "bold")
        p.txt("22", 643, 422, 78, AQUA, a, 800, "c")
        p.line(497, 457, 793, 457, WHITE, 5, a)
        p.txt("54", 643, 552, 78, BLUE, a, 800, "c")
        p.txt("=", 863, 492, 76, GRAY, a, 800)
        p.txt(
            f.fmt(D * 100 * ramp(0.055, 0.536, f.u), 2) + "%",
            1037,
            501,
            124,
            GOLD,
            a,
            800,
        )
        p.bar(115, 715, 1625, D * ease(f.u * 1.59), AQUA, a, 29)
        f.tx("PQ17 ligada|PQ17 on", 114, 814, 38, AQUA, a, 700)
        f.tx("PQ16 ligada|PQ16 on", 1737, 814, 38, BLUE, a, 700, "r")
        p.ret(115 + 1625 * D, 715, 1625 * (1 - D), 29, BLUE, 0.96 * f.b, 8)
    elif k == "periodo":
        p = f.empty("Simulação   /   XL2|Simulation   /   XL2")
        f.title("Corrente no indutor|Inductor current")
        d = csvdata("elevador")
        x = tempo(d)
        v = Grafico(f, (724, 325, 1052, 425), (0, 12), (0.96, 1.52)).grid(
            [1.0, 1.2, 1.4], [0, 2, 4, 6, 8, 10, 12], "A", "µs"
        )
        v.shade(4, 8, BLUE, 0.175)
        v.plot(x, d["lxl2"], BLUE, 2.5 + 9.5 * ramp(0.015, 0.869, u), w=5.8)
        p.ruler(v.X(4), 275, v.X(8), 275, BLUE, f.b)
        f.index("Frequência|Frequency", "250 kHz", 101, 337, AQUA, size=91, width=521)
        f.index("Período|Period", "4 µs", 101, 612, BLUE, f.b, 91, 515)
    elif k == "l121":
        f.cam(
            "XL2",
            34,
            3,
            57,
            0.677,
            0.463,
            turn=-23,
            zoom=0.751,
            tilt=38,
            focus=0.235,
            z=6,
        )
        f.shine("XL2", GOLD, 0.15, 0.447)
        p = f.paint("Valor suposto|Assumed value")
        f.keyline(
            "XL2   /   121",
            "120 µH ?",
            "Hipótese de simulação|Simulation assumption",
            GOLD,
            98,
            235,
            712,
        )
        p.trace(indutor(111, 704, 419, 6), GOLD, 5, a)
    elif k == "delta":
        p = f.empty(MATH)
        f.title("Ondulação de corrente em XL2|Current ripple in XL2")
        p.txt("ΔI  =", 115, 492, 93, WHITE, a, 800)
        f.tx(
            "22 V   ×   2,37 µs|22 V   ×   2.37 µs",
            939,
            407,
            83,
            AQUA,
            a,
            800,
            "c",
            921,
        )
        p.line(497, 458, 1385, 458, WHITE, 5, a)
        p.txt("120 µH", 940, 585, 89, GOLD, f.b, 800, "c")
        f.tx("ΔI  =  V × Δt / L", 939, 794, 51, GRAY, a, "bold", "c")
    elif k == "comparai":
        p = f.empty("Análise   /   ngspice|Analysis   /   ngspice")
        f.title("Do cálculo à simulação|Calculation and simulation")
        for i, (c, name, delta) in enumerate(
            [
                (AQUA, MATH, 22 * (1 - 22 / 54) / (120e-6 * 250000)),
                (BLUE, SIM, 0.4425351148192618),
            ]
        ):
            r = 103 + 841 * i
            t = a * ease((f.dt - i * 0.86) / 0.51)
            f.index(
                name,
                f.fmt(delta, 3) + " A",
                r,
                363,
                c,
                t,
                104,
                742,
                "Pico a pico|Peak to peak",
            )
            p.bar(r, 678, 734, delta / 0.5 * ease((f.dt - i * 0.86) / 1.24), c, t, 14)
        f.chip("120 µH   /   250 kHz", 98, 827, GRAY, a)
    else:
        raise KeyError(k)


def cap14(f):
    k, a, u, _q = f.k, f.a, f.u, f.q
    if k == "r060":
        p, xy, sc = rear(
            f, "b07", 43.3, 11.6, 24, 0.486, 0.46, 0.785, (-1.61, 0.1), 0.16
        )
        f.source = "Foto 07   /   Verso|Photo 07   /   Back"
        for j, r in enumerate(["PR22", "PR78"]):
            x, y = xy((PECAS[r]["x"], PECAS[r]["y"]))
            p.ret(
                x - 1.1 * sc, y - 1.96 * sc, 2.2 * sc, 3.92 * sc, AQUA, 0.83 * a, 11, 4
            )
            f.label(
                (x, y),
                r,
                149 if not j else 1734,
                254 if not j else 673,
                AQUA,
                "R060",
                a=a if not j else f.b,
            )
        f.chip("R060    +    R060", 94, 815, WHITE, f.b, 31)
    elif k == "paralelo":
        p = f.empty("Ligação proposta|Proposed connection")
        f.title("Dois resistores em paralelo|Two resistors in parallel")
        f.index(
            "Equivalente|Equivalent", "30 mΩ", 95, 382, AQUA, f.b, 109, 592, "60 mΩ / 2"
        )
        for j, y in enumerate([376, 740]):
            pts = [
                (896, y),
                (1126, y),
                *(
                    (1126 + (v - y), y + x - 1099)
                    for x, v in resistor(1099, y, 284, 6, 24)
                ),
                (1640, y),
            ]
            p.fluxo(pts, f.t, AQUA, a, 4.7, 89, 136)
            p.txt("60 mΩ", 1264, y - 64, 50, WHITE, a, 800, "c")
            p.txt(("PR22", "PR78")[j], 1264, y + 94, 31, GRAY, a, "mono", "c")
            for x in [896, 1640]:
                p.line(x, y, x, 558, AQUA, 4.7, a)
        for x, d in [(896, -1), (1640, 1)]:
            p.dot(x, 558, 8, WHITE, a)
            p.line(x, 558, x + 134 * d, 558, WHITE, 5, a)
    elif k == "kelvin":
        f.cam(
            (-3.6, 26.4, -2.12),
            31,
            7,
            -68,
            0.514,
            0.462,
            turn=-16,
            tilt=-19,
            zoom=0.881,
            focus=0.15,
        )
        f.shine("PU1 PR5 PR6 PR22 PR78", AQUA, 0.21, 0.48)
        p = f.paint("Percurso proposto|Proposed routing")
        for j, (pts, c, pin) in enumerate(
            [
                (
                    ["PR78.1", (43.36, 11.35), "PR5.1", "PR5.2", (48.15, 8.7), "PU1.4"],
                    GOLD,
                    "CSP",
                ),
                (
                    [
                        "PR78.2",
                        (46.05, 10.05),
                        "PR6.1",
                        "PR6.2",
                        (48.15, 9.50),
                        "PU1.3",
                    ],
                    AQUA,
                    "CSN",
                ),
            ]
        ):
            f.path(
                [
                    xyz(pt, -2.32)
                    if isinstance(pt, str)
                    else (pt[0] - 50, 37.5 - pt[1], -2.32)
                    for pt in pts
                ],
                c,
                a,
                ease(f.u * 1.54),
                w=3.7,
                dash=[11, 10],
            )
            f.label(
                pts[-1],
                pin,
                1701,
                709 if not j else 289,
                c,
                "PU1   /   " + str(4 - j),
                a=min(a, ease(f.dt * 0.68 - j * 0.3)),
            )
        f.chip("Leitura diferencial|Differential sensing", 106, 815, WHITE)
    elif k in ("medir", "limiar"):
        limit = k == "limiar"
        p = f.empty("TI   /   LM5121   •   p. 7" if limit else MATH)
        f.title(
            "Limiar típico de corrente|Typical current limit threshold"
            if limit
            else "Da corrente à tensão|From current to voltage"
        )
        v = Grafico(f, (793, 339, 997, 416), (0, 2.85), (0, 86)).grid(
            [0, 15, 30, 45, 60, 75],
            [0, 0.5, 1, 1.5, 2, 2.5],
            "CSP − CSN   /   mV",
            "A",
            0,
            1,
        )
        x = 1 + 1.5 * ramp(0.031, 0.664, u) if limit else ramp(0.022, 0.587, u)
        v.plot(
            [0, 2.8],
            [0, 84],
            GRAY,
            alpha=0.43,
            w=3.7,
            glow=False,
            head=False,
            dash=[7, 11],
        )
        v.plot([0, 2.8], [0, 84], AQUA, x, w=5.3)
        p.line(v.x, v.Y(30 * x), v.X(x), v.Y(30 * x), GOLD, 2.4, a, dash=[11, 9])
        v.marker(x, GOLD)
        f.index(
            "CSP − CSN",
            "75 mV" if limit else "30 mV",
            94,
            332,
            GOLD,
            size=88,
            width=570,
        )
        f.index(
            "75 mV / 30 mΩ" if limit else "30 mV / 30 mΩ",
            "2,5 A|2.5 A" if limit else "1 A",
            94,
            608,
            AQUA,
            f.b,
            99,
            554,
        )
    elif k == "picoI":
        p = f.empty("Exemplo de conversão|Conversion example")
        f.title("Pico no indutor e média na saída|Inductor peak and average output")
        f.keyline(
            "LM5121",
            "2,5 A|2.5 A",
            "Limite de pico estimado|Estimated peak limit",
            GOLD,
            115,
            288,
            593,
            False,
        )
        f.tx("Saída a 54 V|54 V output", 98, 722, 40, BLUE, f.b, 700)
        d = csvdata("elevador")
        x = tempo(d)
        v = Grafico(f, (803, 326, 981, 416), (0, 12), (0, 2.71)).grid(
            [0.5, 1.5, 2.5], [0, 4, 8, 12], "A", "µs", 1
        )
        p.line(v.x, v.Y(2.5), v.x + v.w, v.Y(2.5), GOLD, 3.4, a, dash=[19, 10])
        v.plot(x, d["lxl2"], AQUA, 12 * ease(u * 1.56))
        v.plot([0, 12], [0.5, 0.5], BLUE, 12 * ease(f.word * 0.75), alpha=f.b)
        p.txt("XL2", 1578, v.Y(1.72), 30, AQUA, a, "mono")
        p.txt("XJ2", 1578, v.Y(0.67), 30, BLUE, f.b, "mono")
    elif k in ("potencia", "entradaI"):
        out = k == "potencia"
        target = "XJ2" if out else "XL2"
        f.cam(
            target,
            51,
            40 if out else -34,
            42,
            0.686,
            0.44,
            turn=-36 if out else 47,
            zoom=0.784,
            tilt=31,
            focus=0.16,
            z=5,
        )
        f.shine("PC64 XJ2" if out else "XL2 PQ9", BLUE if out else AQUA, 0.68, 0.31)
        p = f.paint(
            "Exemplo   /   Carga total|Example   /   Total load" if out else MATH
        )
        if out:
            f.keyline(
                "XJ2   /   P = V × I",
                "27 W",
                "54 V × 0,50 A|54 V × 0.50 A",
                BLUE,
                127,
                255,
                633,
            )
            f.label("XJ2", "54 V", 1755, 663, BLUE)
        else:
            f.keyline(
                "Elevador   /   Entrada|Boost   /   Input",
                "1,23 A|1.23 A",
                "27 W / 22 V",
                AQUA,
                114,
                252,
                633,
            )
            f.chip("Sem perdas|Lossless case", 97, 691, AQUA, f.b, 34)
            f.label("XL2", "XL2", 1735, 708, GOLD)
    elif k == "filtro54":
        f.cam(
            (25.06, 22.7, -2.61),
            54,
            12,
            -61,
            0.516,
            0.439,
            turn=-32,
            tilt=-25,
            zoom=0.79,
            focus=0.192,
        )
        f.shine("PL10 PL1 PC7 PC6", BLUE, 0.62, 0.42)
        p = f.paint(HYP)
        f.label("PL10", "PL10", 116, 248, BLUE, "1R0")
        f.label("PL1", "PL1", 1696, 259, GOLD)
        f.label("PC7", "PC7", 311, 629, ICE, a=f.b)
        f.label("PC6", "PC6", 1709, 680, AQUA, a=f.b)
        f.foot("54 V", "Filtro de saída|Output filter")
    elif k == "limites":
        aparelho(f, True)
        f.source = "Especificação do UDR|UDR specification"
        f.keyline(
            "PoE   /   LAN 3 + LAN 4",
            "15,4 W|15.4 W",
            "Máximo por porta|Maximum per port",
            BLUE,
            115,
            222,
            641,
        )
        f.tx(
            "Fonte interna   /   50 W|Internal supply   /   50 W",
            98,
            635,
            36,
            GRAY,
            f.b,
            700,
            maxw=581,
        )
        f.chip("44–57 V", 95, 758, ICE, f.b, 33)
    else:
        raise KeyError(k)


def cargas(f):
    a, k = f.a, f.k
    p = f.empty("Bancada virtual|Virtual test bench")
    step = k == "degrau"
    f.title(
        "Degrau de carga em XJ2|Load step at XJ2"
        if step
        else "As duas cargas|Two loads"
    )
    if not step:
        for i, (name, col, R) in enumerate(
            [("J3   /   22 V", AQUA, 44), ("XJ2   /   54 V", BLUE, 180)]
        ):
            b = min(a, ease(f.dt / 0.62 - i * 0.52)) if k == "cargas" or not i else f.b
            x = 159 + i * 888
            p.cap(name, x, 349, 654, col, b, 32)
            pts = [
                (x + 16, 431),
                (x + 527, 431),
                (x + 527, 505),
                *resistor(x + 527, 505, 188, 5, 24),
                (x + 527, 781),
                (x + 16, 781),
            ]
            p.fluxo(pts, f.t, col, b, 4.5, 88, 154)
            capacitancia(p, x + 16, 606, 350, WHITE, b, 61)
            p.txt("+", x + 59, 559, 38, WHITE, b, 800)
            if k == "cargas":
                f.tx("Carga|Load", x + 300, 613, 38, WHITE, b, 700, "c")
            else:
                p.txt(str(R) + " Ω", x + 282, 630, 66, WHITE, b, 800, "c")
        if k == "cargas":
            f.chip(
                "Capacitores pré-carregados|Precharged capacitors", 630, 838, GOLD, f.b
            )
        return
    phase = ramp(0.202, 0.405, f.u)
    f.keyline(
        "XJ2   /   1,5 ms|XJ2   /   1.5 ms",
        "108 Ω" if phase > 0.5 else "180 Ω",
        "180 Ω  ∥  270 Ω" if phase > 0.5 else "54 V",
        VIOLET,
        104,
        368,
        693,
        False,
    )
    for y in (331, 802):
        p.line(830, y, 1735, y, BLUE, 4, a)
    for i, (x, ohms) in enumerate([(982, 180), (1503, 270)]):
        b = a * (1 if not i else 0.47 + 0.53 * phase)
        p.trace(
            [(x, 454), (x, 488), *resistor(x, 488, 216, 5, 24), (x, 802)], GRAY, 4, b
        )
        if i == 0:
            p.line(x, 331, x, 454, BLUE, 4, b)
        else:
            from grafia import chave

            chave(p, x, 331, phase, BLUE, pi / 2, 123, a)
        path = [(x, 331), (x, 488), *resistor(x, 488, 216, 5, 24), (x, 802)]
        p.fluxo(path, f.t, BLUE, a if not i else a * phase, 4.4, 74, 151)
        p.txt(str(ohms) + " Ω", x + 64, 608, 42, WHITE, b, 800)
        for y in [331, 802]:
            p.dot(x, y, 7, WHITE, a)


def ensaio(f):
    p = f.empty("Ensaio virtual   /   ngspice|Virtual load test   /   ngspice")
    a, q, k = f.a, f.q, f.k
    d = csvdata("degrau_nominal")
    x = d["tempo_s"] * 1000
    # O traço do CSV é reamostrado a cada 4 µs. Os extremos e as médias
    # vêm dos pontos em passo adaptativo do mesmo ensaio.
    sinais = RESULT["chaveamento"]["nominal"]
    t54 = 1000 * sinais["out54"]["tempo_minimo_s"]
    t22 = 1000 * sinais["out22"]["tempo_minimo_s"]
    dual = k in ("cai22", "recupera")
    results = k == "recupera"
    if not dual:
        f.title("A resposta dos 54 V|The 54 V response")
        v = Grafico(f, (751, 326, 1024, 445), (0.9, 3.9), (52.67, 54.14)).grid(
            [52.8, 53.2, 53.6, 54], [1, 1.5, 2, 2.5, 3, 3.5], "XJ2   /   V", "ms", 1, 1
        )
        v.marker(1.5, VIOLET)
        if k == "cai54":
            end = 1.14 + 0.8 * q
            f.index(
                "Carga aplicada|Load applied",
                "1,5 ms|1.5 ms",
                100,
                416,
                VIOLET,
                size=96,
                width=569,
                extra="180 Ω  →  108 Ω",
            )
        else:
            end = t54 + (3.9 - t54) * q
            f.index(
                "Mínimo   /   XJ2|Minimum   /   XJ2",
                f.fmt(sinais["out54"]["min_degrau"], 2) + " V",
                100,
                402,
                BLUE,
                size=100,
                width=554,
                extra="≈ " + f.fmt(t54, 2) + " ms",
            )
            p.spark(v.X(t54), v.Y(sinais["out54"]["min_degrau"]), GOLD, a, 8)
        v.plot(x, d["out54"], BLUE, end, w=5.8)
        return
    if results:
        f.title("Média dos últimos 2 ms|Average over the final 2 ms")
    else:
        f.title("As duas saídas caem|Both outputs dip")
    for j, (name, color, limits, ticks, tmin) in enumerate(
        [
            ("out54", BLUE, (52.69, 54.13), [52.8, 53.4, 54], t54),
            ("out22", AQUA, (21.55, 22.09), [21.6, 21.8, 22], t22),
        ]
    ):
        span = 8 if results else 5
        v = Grafico(f, (732, 305 + j * 284, 1047, 198), (0, span), limits).grid(
            ticks,
            [] if not j else list(range(0, span + 1, 1 if span == 5 else 2)),
            "XJ2   /   V" if not j else "J3   /   V",
            "" if not j else "ms",
            1,
            c=color,
        )
        v.marker(1.5, VIOLET)
        if results:
            v.shade(6, 8, color, 0.14)
            v.plot(x, d[name], color, 5 + 3 * ramp(0.001, 0.672, f.u))
            f.index(
                "XJ2" if not j else "J3",
                f.fmt(sinais[name]["media"], 3) + " V",
                98,
                345 + j * 284,
                color,
                a * ease((f.dt - 0.73 - j * 0.568) / 0.68),
                78,
                511,
            )
        else:
            end = 4.81 if not j else 0.41 + 4.4 * ramp(0.02, 0.94, f.u)
            v.plot(x, d[name], color, end)
            f.index(
                "XJ2" if not j else "J3",
                "54 V" if not j else "22 V",
                98,
                345 + j * 284,
                color,
                a,
                87,
                521,
            )
            if end > tmin:
                nivel = sinais[name]["min_degrau"]
                px, py = v.X(tmin), v.Y(nivel)
                brilho = a * ramp(tmin, tmin + 0.38, end)
                p.spark(px, py, color, brilho, 7)
                legenda = (
                    f.tr("Mín. |Min. ")
                    + f.fmt(nivel, 2)
                    + " V   •   "
                    + f.fmt(tmin, 3)
                    + " ms"
                )
                f.tx(legenda, 98, 514 + j * 284, 33, color, brilho, 700, maxw=507)
                espera = a * ramp(0.57, 0.66, f.u)
                p.line(px, py, px, 548, GOLD, 2.6, 0.82 * espera, dash=[9, 8])
                if j:
                    p.ruler(v.X(t54), 548, px, 548, GOLD, espera)
                    f.tx(
                        "Δt ≈ " + f.fmt(t22 - t54, 2) + " ms",
                        px + 32,
                        558,
                        33,
                        GOLD,
                        espera,
                        750,
                    )


def cap15(f):
    k, a, u, _q = f.k, f.a, f.u, f.q
    if k == "voltar":
        camera_ir(f, True)
    elif k in ("cargas", "inicial", "degrau"):
        cargas(f)
    elif k == "salto":
        p = f.empty("A 54 V nominais|At a nominal 54 V")
        f.title("Demanda de corrente no ramo de 54 V|Current demand on the 54 V rail")
        v = Grafico(f, (755, 333, 1023, 411), (0, 3), (0.23, 0.57)).grid(
            [0.3, 0.4, 0.5], [0, 0.5, 1, 1.5, 2, 2.5, 3], "A", "ms", 1, 1
        )
        v.marker(1.5, GOLD)
        end = 3 * ramp(0, 0.882, u)
        v.plot([0, 1.5, 1.505, 3], [0.3, 0.3, 0.5, 0.5], BLUE, end, w=6)
        for j, (res, curr) in enumerate([(180, 0.30), (108, 0.50)]):
            f.index(
                "54 V / " + str(res) + " Ω",
                f.fmt(curr, 2) + " A",
                97,
                337 + 258 * j,
                AQUA if not j else BLUE,
                a if not j else f.b,
                91,
                529,
            )
    elif k in ("cai54", "minimo", "cai22", "recupera"):
        ensaio(f)
    elif k == "spice":
        p = f.empty("Modelo comum   /   127 V|Shared model   /   127 V")
        f.title("O mesmo ensaio em dois simuladores|One test in two simulators")
        for j, (name, val, c) in enumerate(
            [("ngspice 42", 52.8503, BLUE), ("LTspice 26.2.1", 52.8496, AQUA)]
        ):
            x = 98 + j * 885
            b = a * ease((f.dt - 0.53 * j) / 0.72)
            f.index(
                name,
                f.fmt(val, 4) + " V",
                x,
                403,
                c,
                b,
                94,
                744,
                "Mínimo   /   XJ2|Minimum   /   XJ2",
            )
        p.line(99, 683, 1789, 683, GRAY, 2, a * 0.43)
        f.tx(
            "Diferença    ≈    0,7 mV|Difference    ≈    0.7 mV",
            108,
            799,
            53,
            GOLD,
            f.b,
            700,
        )
    elif k == "ti":
        p = f.empty("Simulação   /   ngspice|Simulation   /   ngspice")
        f.title("Após a queda de tensão|After the dip")
        for j, (file, col, tag, desc, key) in enumerate(
            [
                (
                    "degrau_nominal",
                    BLUE,
                    "Dois estágios|Two stages",
                    "Controle simplificado|Simplified control",
                    "out54",
                ),
                (
                    "fabricante/lm_carga",
                    AQUA,
                    "LM5121   /   TI",
                    "Entrada fixa de 22 V|Fixed 22 V input",
                    "v54_V",
                ),
            ]
        ):
            d = csvdata(file)
            x = d["tempo_s"] * 1000
            y = d[key]
            x0 = 177 + 880 * j
            f.tx(tag, x0, 304, 46, col, a, 800)
            f.tx(desc, x0, 367, 33, GRAY, a, 600)
            v = Grafico(f, (x0, 479, 701, 275), (1.15, 4.42), (52.75, 54.3)).grid(
                [53, 53.5, 54], [1.5, 2, 2.5, 3, 3.5, 4], "V", "ms", 1, 1
            )
            v.marker(1.5, VIOLET)
            v.plot(x, y, col, 1.28 + 3.14 * ramp(0.001, 0.901, u))
    elif k == "partidati":
        p = f.empty(
            "Partida simulada   /   LM5121   •   TI|Simulated startup   /   LM5121   •   TI"
        )
        f.title("Partida com a saída descarregada|Starting with the output discharged")
        d = csvdata("fabricante/lm_rampa")
        x = d["tempo_s"] * 1000
        y = d["v54_V"]
        v = Grafico(f, (777, 327, 999, 441), (0, 6.5), (-3, 68)).grid(
            [0, 20, 40, 54, 62], [0, 1, 2, 3, 4, 5, 6], "V", "ms", 0
        )
        p.line(v.x, v.Y(54), v.x + v.w, v.Y(54), GOLD, 2.7, a, dash=[14, 10])
        v.plot(x, y, VIOLET, 6.5 * ramp(0.017, 0.843, u), w=5.1)
        b = a * ramp(0.427, 0.58, u)
        p.spark(v.X(x[y.argmax()]), v.Y(y.max()), RED, b, 10)
        f.index(
            "Pico simulado|Simulated peak",
            f.fmt(float(y.max()), 2) + " V",
            96,
            373,
            RED,
            b,
            101,
            581,
            "3,66 ms|3.66 ms",
        )
        f.chip("SS   /   18 nF   •   180 Ω", 94, 741, GRAY)
    elif k == "incerto":
        f.cam(
            "PC64",
            49,
            34,
            48,
            0.675,
            0.455,
            turn=-59,
            tilt=29,
            zoom=0.79,
            focus=0.21,
            z=4.9,
        )
        f.shine("PC64 PC5", VIOLET, 0.34, 0.4)
        p = f.paint("Resposta física desconhecida|Hardware response unknown")
        f.keyline(
            "Condições iniciais|Initial conditions",
            "Partida|Startup",
            "A resposta real está em aberto.|Hardware behavior is still unknown.",
            VIOLET,
            100,
            225,
            688,
        )
        f.chip("Modelo do LM5121|LM5121 model", 99, 702, WHITE, f.b)
    else:
        raise KeyError(k)


def cap16(f):
    k, a, q, u = f.k, f.a, f.q, f.u
    g = f.g
    if k == "juntar":
        p = exploded(f, 1 - ramp(0.015, 0.783, u), 208 - 48 * q, 0.513)
        f.foot("01   /   J1", "O caminho de um pulso|Following one pulse")
        f.label("J1", "CA|AC", 1773, 322, GOLD, a=f.b)
    elif k == "caminho":
        g.cam(
            (19, -13, 10),
            123 - 24 * q,
            33 - 54 * q,
            54 + 17 * q,
            0.512,
            0.46,
            1,
            70,
            0.061,
        )
        for j, (ref, col) in enumerate(
            [
                ("J1 XF1 MOV1", ORANGE),
                ("C23 XL1 XC5", GOLD),
                ("XBR1", ORANGE),
                ("XC1 XC2", GOLD),
            ]
        ):
            g.glow(
                ref,
                col,
                0.18
                + 0.66 * window(0.205 * j - 0.108, 0.19 + 0.208 * j + 0.14, u, 0.132),
                0.33 if j == 0 else None,
            )
        p = f.paint("Fluxo funcional|Functional path")
        route = ["J1", "XF1", (27, -5, 15.8), "XL1", "XBR1", "XC2", "XC1"]
        f.path(route, ORANGE, a, ramp(0.002, 0.927, u), w=4.5, speed=246, dash=[9, 7])
        f.label("XL1", "Filtro|Filter", 1715, 232, GOLD)
        f.label("XBR1", "Ponte|Bridge", 1648, 707, ORANGE, a=a * ramp(0.26, 0.41, u))
        f.label("XC1", "Reserva|Storage", 151, 294, GOLD, a=a * ramp(0.561, 0.707, u))
    elif k == "campo":
        g.only("T1")
        g.hide(SAIDAS)
        g.bobinas()
        s = ramp(0.075, 0.463, u)
        for name, v in [
            ("faixa", 52),
            ("ferrite_superior", 47),
            ("ferrite_inferior", -43),
            ("base", -37),
            ("isolamento", 36),
            ("folha", 34),
            ("N4", -31),
            ("N3", 27),
        ]:
            g.move("T1/" + name, (0, 0, s * v))
        g.cam(
            T1,
            72 - 34 * s,
            -37 + 145 * q,
            39 - 21 * s,
            0.656,
            0.471,
            13 - 26 * q,
            70,
            0.127,
        )
        g.glow("T1/N1", ORANGE, 0.12 + 0.76 * s * (1 - f.s), 0.749)
        g.glow("T1/N2", AQUA, 0.11 + 0.86 * f.s)
        p = f.paint("Modelo de T1   /   Semitel|T1 model   /   Semitel")
        f.keyline("Flyback", "31   /   4", "Espiras|Turns", GOLD, 103, 226, 673)
        for i, (name, col) in enumerate(
            [("Primário|Primary", ORANGE), ("Secundário|Secondary", AQUA)]
        ):
            val = s * (1 - f.s) if not i else f.s
            f.tx(name, 99, 552 + 121 * i, 34, col, a, 700)
            p.bar(100, 585 + 121 * i, 476, val, col, a, 7)
    elif k == "farol":
        f.cam(
            (-32, 4.55, -2.24),
            72,
            -4,
            -65,
            0.504,
            0.479,
            turn=17,
            zoom=0.858,
            tilt=-14,
            focus=0.095,
        )
        g.glow("D6", AQUA, 0.88, 0.37)
        g.glow("U8", GOLD, 0.19 + 0.67 * f.s)
        g.glow("U7", ICE, 0.52)
        p = f.paint("Fluxo funcional|Functional path")
        f.label("D6", "D6", 1736, 658, AQUA, "Retificação|Rectification")
        f.label("U8", "U8", 113, 231, GOLD, "Controle óptico|Optical feedback", a=f.b)
        f.path(["D6.3", (-22.75, 13.2, -2.5), "T1.B"], AQUA, a, ease(u * 2.16), 5)
        f.path(
            ["U7", (-42.6, 5.11, -3.2), "U8", (-42.34, -6.46, -2.5)],
            GOLD,
            f.b,
            ease(f.word * 0.71),
            4.9,
            dash=[11, 8],
        )
    elif k == "resposta":
        f.cam((2, 1, 7), 167, -8, 51, 0.636, 0.468, turn=36, zoom=0.921, focus=0.053)
        g.glow("T1", GOLD, 0.51, 0.33)
        f.shine("J3 XC4 XC3", AQUA, 0.59, None)
        f.shine("XJ2 PC5 PC64 XL2 PQ16 PQ17", BLUE, 0.83 * f.s, None)
        p = f.paint("Arquitetura proposta|Proposed architecture")
        p.dark("l", 0.987, 0.501)
        for i, (name, v, col) in enumerate(
            [("Flyback", "22 V", AQUA), ("Elevador|Boost converter", "54 V", BLUE)]
        ):
            b = a if i == 0 else f.b
            p.cap(f.tr(name).upper(), 98, 226 + 313 * i, 580, col, b, 31)
            p.txt(v, 91, 406 + 313 * i, 147, col, b, 800)
            x, y = g.point(("J3", "XJ2")[i])
            p.focusring(x, y, 43, col, b, f.t)
        f.path(
            ["XC4", (-16.3, 29.1, 9.1), "XL2", "PQ16", "PC64", "XJ2"],
            BLUE,
            f.b,
            ease(f.word * 0.649),
            4.3,
            226,
            dash=[10, 9],
        )
    elif k == "abertos":
        f.cam("U4", 30, -4, -64, 0.67, 0.458, turn=24, zoom=0.53, tilt=-22, focus=0.187)
        g.glow("U4", GOLD, 0.21, 0.51)
        p = f.paint("Conectividade   /   R09|Connectivity   /   R09")
        f.keyline(
            "R09   /   313",
            "13",
            "Terminais sem destino|Unassigned terminals",
            GOLD,
            146,
            225,
            636,
        )
        f.chip("U4   /   4, 9, 10", 99, 706, GOLD, f.b, 33)
        for j, n in enumerate([4, 9, 10]):
            xy = g.point("U4." + str(n))
            b = a * ramp(0.324 + 0.091 * j, 0.473 + 0.101 * j, u)
            p.focusring(*xy, 25 + 9 * q, GOLD, b, f.t)
            p.spark(*xy, GOLD, b, 4.8)
    elif k == "desafio":
        lente(
            f,
            "M01",
            (0.482, 0.428),
            -60,
            1656,
            "U4   /   10 pinos|U4   /   10 pins",
            "uP9307PSAA",
            "Qual é a pinagem?|What is the pinout?",
            GOLD,
            "Conhece a ficha técnica?|Have you seen the data sheet?",
            x=830,
        )
    elif k == "fim":
        f.header = False
        g.cam(
            (1, -2, 5),
            178 + 9 * q,
            -38 + 98 * q,
            42 - 14 * q,
            0.656,
            0.461,
            2 - 7 * q,
            81,
            0.089,
        )
        g.scan = 2.21 * u - 0.696
        g.lum = 1.17
        p = f.paint()
        p.dark("l", 0.998, 0.524)
        p.cap(
            f.tr("Por dentro da fonte|Inside the power supply").upper(),
            101,
            202,
            689,
            GOLD,
            a,
            28,
        )
        p.txt("UniFi", 100, 345, 86, GRAY, a, 800)
        p.txt("Dream", 92, 477, 129, WHITE, a, 800)
        p.txt("Router", 92, 607, 129, WHITE, a, 800)
        p.line(101, 678, 680, 678, GOLD, 4, a, ease(u / 0.278))
        f.tx(
            "Fotos, curvas e modelo 3D|Photos, plots and 3D model",
            101,
            761,
            39,
            WHITE,
            f.b,
            700,
            maxw=737,
        )
        f.tx(
            "Links na descrição|Links in the description", 101, 823, 34, GOLD, f.b, 600
        )
    else:
        raise KeyError(k)
