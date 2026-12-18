"""Do fechamento do fluxo magnético à segunda etapa da fonte."""

import csv
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from cinema import (
    AQUA,
    BLUE,
    DATA,
    GOLD,
    GRAY,
    HAZE,
    HYP,
    ICE,
    INK,
    MICRO,
    MODEL,
    NAVY,
    ORANGE,
    PECAS,
    RED,
    T1,
    VIOLET,
    WHITE,
    Grafico,
    bezier,
    csvdata,
    ease,
    mix,
    ramp,
    xyz,
)
from texto import ROOT

# isort: split
from arte import RECT, caminho, imagem, sk
from grafia import capacitancia, chave, diodo, indutor, rear, resistor


def lente(f, name, pt, ang, width, caption, tit, sub="", c=VIOLET, detail="", x=744):
    """Janela óptica animada sobre um quadro do microscópio, com horizonte corrigido."""
    p = f.empty(f.tr(MICRO) + "   /   " + name)
    a = f.a
    y, w, h = 159, 1822 - x, 666
    p.c.save()
    p.c.clipRRect(sk.RRect.MakeRectXY(RECT(x, y, w, h), 17, 17), doAntiAlias=True)
    p.c.translate(x + w / 2, y + h / 2)
    p.c.rotate(ang)
    img = imagem(caminho(name))
    width *= 0.975 + 0.054 * f.q
    height = width * img.height() / img.width()
    p.photo(name, -width * pt[0], -height * pt[1], width, height)
    p.c.restore()
    p.ret(x, y, w, h, WHITE, 0.28 * a, 17, 2)
    f.chip(name, x + 28, y + 58, c, a)
    f.keyline(caption, tit, sub, c, 85, 284, x - 153, False)
    if detail:
        f.tx(detail, 100, 628, 35, c, f.b, 700, maxw=x - 161)
    return p


def fluxos(f):
    g = f.g
    k, a, q = f.k, f.a, f.q
    leak = k == "vazando"
    g.only("T1/N1 T1/N2")
    g.bobinas()
    g.cam(
        T1,
        63 - 7 * q,
        (-53 if not leak else 19) + 72 * q,
        26 - 16 * q,
        0.659,
        0.457,
        -17 + 8 * q,
        60,
        0.031,
    )
    g.glow("T1/N2", AQUA, 0.57).glow("T1/N1", ORANGE, 0.24)
    p = f.paint("Fluxo ilustrativo|Illustrative flux")
    f.keyline(
        "T1   /   N1 + N2",
        "Dispersão|Leakage" if leak else "Fluxo comum|Shared flux",
        "" if not leak else "Indutância em série|Series inductance",
        ORANGE if leak else AQUA,
        83,
        227,
        630,
        False,
    )
    phi = np.linspace(0, 2 * pi, 150)
    for n in range(8):
        local = n >= 5
        theta = 0.4 * pi * (n - 1) + 0.4 * q
        rho = (3.34 if local else 6.51) * (1 + np.cos(phi))
        z = 8.68 + np.sin(phi) * (7.35 if local else 10.44)
        pts = g.proj(
            np.column_stack([T1[0] + rho * cos(theta), T1[1] + rho * sin(theta), z])
        )
        b = min(a, ease((f.dt - 0.172 * n) / 0.84)) if not leak else a
        if local:
            b *= 1 if leak else f.s
        p.fluxo(
            pts,
            f.t,
            ORANGE if local else AQUA,
            b * (0.91 if local else 0.37 if leak else 0.78),
            3.3 if local else 2.6,
            119,
            132,
            dash=[13, 9] if local else None,
        )
    if leak:
        p.line(104, 641, 211, 641, GRAY, 3, a)
        p.trace(indutor(211, 641, 286, 5), ORANGE, 5, a)
        p.line(497, 641, 604, 641, GRAY, 3, a)
        f.tx("E = ½ L I²", 101, 768, 51, GOLD, f.b, 700)
    else:
        for i, (c, txt) in enumerate(
            [(AQUA, "Compartilhado|Coupled"), (ORANGE, "Disperso|Leakage")]
        ):
            v = 571 + i * 99
            b = a if i == 0 else f.b
            p.line(104, v, 205, v, c, 5, b, dash=None if not i else [14, 11])
            f.tx(txt, 237, v + 13, 37, GRAY, b, 700)


def grampo(f):
    a = f.a
    p = f.empty("Circuito proposto|Proposed circuit")
    f.title("O grampo RCD|The RCD clamp")
    f.tx("Dreno|Drain", 116, 574, 46, WHITE, a, 700)
    p.line(318, 559, 771, 559, ORANGE, 4, a)
    p.line(771, 327, 771, 773, GOLD, 4, a)
    p.line(1427, 327, 1427, 773, ICE, 4, a)
    p.line(1427, 559, 1548, 559, ICE, 4, a)
    f.tx("Barramento|DC bus", 1580, 574, 42, ICE, a, 700, "l", 274)
    for y, name in [(327, "C2"), (559, "R37"), (773, "R38")]:
        if name == "C2":
            p.line(771, y, 1086, y, GOLD, 4, a)
            p.line(1112, y, 1427, y, GOLD, 4, a)
            for x in (1086, 1112):
                p.line(x, y - 52, x, y + 52, GOLD, 7, a)
        else:
            zig = [
                (771, y),
                (979, y),
                *(
                    (979 + (v - y), y + x - 1099)
                    for x, v in resistor(1099, y, 240, 5, 22)
                ),
                (1427, y),
            ]
            p.trace(zig, GRAY, 3.7, a)
            p.fluxo(zig, f.t, RED, f.b, 4, 106, 128)
            p.halo(1099, y, 158, RED, 0.36 * f.b)
            p.txt("261 kΩ", 1255, y - 64, 30, RED, f.b, 700, "c")
        p.txt(name, 903, y - 65, 37, GOLD if name == "C2" else RED, a, 800, "c")
    for x in (771, 1427):
        p.dot(x, 559, 8, WHITE, a)
    p.fluxo(
        [(318, 559), (771, 559), (771, 327), (1075, 327)],
        f.t,
        GOLD,
        a * (1 - 0.86 * f.s),
        5,
        104,
        198,
    )
    diodo(p, 555, 559, 0, 47, ORANGE, a)
    p.txt("D10", 555, 461, 43, ORANGE, a, 800, "c")
    f.tx("Pico|Spike", 553, 673, 37, GRAY, a, 600, "c")


def compare_peak(f):
    single = f.k == "dreno"
    charge = f.k == "coss"
    a = f.a
    p = f.empty("Simulação   /   127 V|Simulation   /   127 V")
    if single:
        f.title("A abertura de XQ1|When XQ1 turns off")
        v = Grafico(f, (790, 303, 999, 472), (-0.125, 0.815), (-18, 500)).grid(
            [0, 100, 200, 300, 400],
            [0, 0.2, 0.4, 0.6, 0.8],
            "Dreno   /   V|Drain   /   V",
            "µs",
            0,
            1,
        )
        v.marker(0, ORANGE)
        d = csvdata("pico_nominal")
        x, y = d["apos_abertura_us"], d["dreno"]
        t = mix(-0.125, 0.815, 0.75 * ramp(0.07, 1, f.u) + 0.25 * ramp(0.02, 0.41, f.u))
        v.plot(x, y, RED, t, w=5.1)
        f.index(
            "Dispersão de 3,34 µH|Leakage of 3.34 µH",
            f.fmt(np.max(y), 1) + " V",
            95,
            375,
            RED,
            f.b,
            106,
            577,
            "Pico no dreno|Drain peak",
        )
        p.spark(v.X(x[y.argmax()]), v.Y(y.max()), RED, f.b, 9)
        return
    f.title(
        "Capacitância de saída variável|Voltage-dependent output capacitance"
        if charge
        else "O pico depende da dispersão|Leakage changes the peak",
        sz=60,
    )
    v = Grafico(f, (790, 311, 984, 465), (-0.094, 0.63), (-20, 760)).grid(
        [0, 200, 400, 600],
        [0, 0.2, 0.4, 0.6],
        "VDS   /   V" if charge else "Dreno   /   V|Drain   /   V",
        "µs",
        0,
        1,
    )
    v.marker(0, GRAY)
    for j, (name, c, leg) in enumerate(
        [
            (
                "microscopia/pico_carga" if charge else "pico_nominal",
                ICE,
                "3,34 µH|3.34 µH",
            ),
            ("microscopia/pico_dispersao" if charge else "pico_limite", RED, "25 µH"),
        ]
    ):
        d = csvdata(name)
        x, y = d["apos_abertura_us"], d["Vds_V" if charge else "dreno"]
        pos = ramp(0.01 + j * 0.204, 0.666 + j * 0.2, f.u)
        v.plot(x, y, c, mix(-0.094, 0.63, pos), w=4.7)
        reveal = ramp(0.154 + 0.216 * j, 0.267 + 0.216 * j, f.u) * a
        p.spark(v.X(x[y.argmax()]), v.Y(y.max()), c, reveal, 7.7)
        f.index(
            leg, f.fmt(float(y.max()), 1) + " V", 95, 335 + 277 * j, c, reveal, 85, 547
        )
    f.chip(
        "Coss   /   C2 = 2,2 nF|Coss   /   C2 = 2.2 nF"
        if charge
        else "Chave simples|Simple switch",
        95,
        821,
        GRAY,
        a,
        26,
    )


def cap9(f):
    k, a, _q, _u = f.k, f.a, f.q, f.u
    g = f.g
    if k in ("dispersao", "vazando"):
        fluxos(f)
    elif k in ("dreno", "picoD", "coss"):
        compare_peak(f)
    elif k == "grampo":
        f.cam(
            (-24.2, -8.26, -2.6),
            44,
            -2,
            -67,
            0.556,
            0.446,
            turn=31,
            zoom=0.797,
            tilt=15,
            focus=0.27,
        )
        f.shine("D10 C2 R37 R38", ORANGE, 0.28, 0.41)
        p = f.paint("Grampo proposto|Proposed clamp")
        for j, (ref, lbl, x, y, c) in enumerate(
            [
                ("D10", "Diodo|Diode", 141, 420, ORANGE),
                ("C2", "Capacitor", 590, 213, AQUA),
                ("R37", "R37", 1725, 306, GOLD),
                ("R38", "R38", 1751, 598, GOLD),
            ]
        ):
            f.label(
                ref,
                lbl,
                x,
                y,
                c,
                "261 kΩ" if j > 1 else ref,
                a=min(a, ease((f.dt - 0.56 * j) / 0.495)),
            )
        f.foot("D10   /   C2   /   R37 + R38", "Grampo RCD?|RCD clamp?")
    elif k == "rcd":
        grampo(f)
    elif k in ("mediaL", "limiteL"):
        p = f.empty("Semitel   /   p. 7" if k == "mediaL" else "Semitel   /   p. 4")
        f.title("Indutância de dispersão|Leakage inductance")
        if k == "mediaL":
            vals = np.array([3.31, 3.35, 3.34, 3.35, 3.36])
            f.keyline(
                "Média da ficha|Data sheet mean",
                "3,34 µH|3.34 µH",
                "5 amostras   /   ATQ27-455|5 samples   /   ATQ27-455",
                ORANGE,
                94,
                354,
                604,
                False,
                a=f.b,
            )
            v = Grafico(f, (812, 310, 957, 464), (0.5, 5.5), (3.28, 3.39)).grid(
                [3.30, 3.32, 3.34, 3.36, 3.38],
                [1, 2, 3, 4, 5],
                "µH",
                "Amostra|Sample",
                2,
            )
            for i, val in enumerate(vals):
                x = v.X(i + 1)
                y = v.Y(val)
                r = ease((f.dt - 0.288 * i) / 0.57) * a
                p.line(x, v.Y(3.28), x, mix(v.Y(3.28), y, r), ICE, 6, r)
                p.spark(x, y, ICE, r, 9)
                p.txt(f.fmt(val, 2), x, y - 31, 34, WHITE, r, 800, "c")
            p.line(v.x, v.Y(3.34), v.x + v.w, v.Y(3.34), ORANGE, 4, f.b, dash=[12, 9])
        else:
            f.index(
                "Entrada simulada|Simulated input",
                "127 V",
                101,
                354,
                GOLD,
                f.b,
                111,
                531,
                "60 Hz",
            )
            for i, (v, c, lb) in enumerate(
                [(3.34, ICE, "Média|Average"), (25, RED, "Limite|Upper limit")]
            ):
                y = 349 + 261 * i
                f.tx(lb, 745, y, 44, c, a, 700)
                p.txt(f.fmt(v, 0 if i else 2) + " µH", 1781, y, 62, WHITE, a, 800, "r")
                p.bar(746, y + 68, 1028, v / 25 * ease(f.dt * 0.78), c, a, h=23)
    elif k == "dissipa":
        f.cam(
            (-20.6, -7.6, -2.3),
            25,
            16,
            -57,
            0.699,
            0.429,
            turn=33,
            zoom=0.71,
            tilt=-29,
            focus=0.19,
        )
        b = ramp(-0.32, 1.17, f.word)
        g.glow("R37 R38", RED, 0.38 + 0.97 * b, 0.32)
        p = f.paint("Simulação   /   Chave simples|Simulation   /   Simple switch")
        f.keyline(
            "R37 + R38   /   Total",
            "1,72 W|1.72 W" if b > 0.5 else "0,50 W|0.50 W",
            "25 µH" if b > 0.5 else "3,34 µH|3.34 µH",
            RED,
            115,
            261,
            581,
        )
        for j, r in enumerate(("R37", "R38")):
            x, y = g.point(r)
            p.halo(x, y, 115 + 111 * b, RED, 0.18 + 0.27 * b)
            f.label(r, r, 1741, 267 + 472 * j, RED, "261 kΩ")
        f.chip("127 V   /   60 Hz", 90, 744, GRAY)
    elif k == "margem":
        g.only("XQ1")
        f.cam(
            "XQ1",
            42,
            27,
            23,
            0.702,
            0.479,
            turn=99,
            zoom=0.8,
            tilt=31,
            roll=-13,
            z=10.7,
        )
        g.glow("XQ1", RED, 0.25)
        p = f.paint("Componente candidato|Candidate part")
        f.keyline(
            "HCI70R600   ?",
            "700 V",
            "Referência de catálogo|Data sheet rating",
            RED,
            117,
            224,
            694,
            False,
        )
        f.tx("Margem desconhecida|Unknown margin", 99, 651, 44, RED, f.b, 700, maxw=713)
        f.tx(
            "Faltam medições na placa.|No board measurements.",
            99,
            730,
            37,
            GRAY,
            f.b,
            600,
            maxw=689,
        )
    else:
        raise KeyError(k)


@lru_cache(1)
def passos():
    with (ROOT / "revisao09/analise/diodos.csv").open() as arq:
        return [
            (r["foto"], float(r["passo_D6_ou_faixa_D11_mm"]))
            for r in csv.DictReader(arq, delimiter=";")
            if r["ref"] == "D6"
        ]


def pico_diodo(f):
    a, k = f.a, f.k
    both = k == "comD"
    single = k == "passo40"
    detail = k == "janela"
    p = f.empty(
        "Simulação   /   230 V   •   Coss variável|Simulation   /   230 V   •   Variable Coss"
    )
    if both:
        top = "D11   /   Hipótese de 100 V|D11   /   A 100 V hypothesis"
        name = "retorno/supressor_fino"
    elif detail:
        top = "Quanto dura o pico?|How long does the peak last?"
        name = "retorno/precisao"
    else:
        top = "D6   /   Tensão inversa sem D11|D6   /   Reverse voltage without D11"
        name = "retorno/precisao"
    f.title(top)
    d = csvdata(name)
    x = d["tempo_ns"]
    if detail:
        # Recorte da comutação crítica. A duração acima de 100 V é a maior do ensaio aq5.
        ends = (6, 24)
        ticks = [6, 10, 14, 18, 22]
        f.index(
            "Acima de 100 V|Above 100 V",
            "4,6 ns|4.6 ns",
            98,
            343,
            RED,
            a,
            101,
            579,
            "Maior intervalo   /   aq5|Longest interval   /   aq5",
        )
        f.barlist(
            [
                ("Passo de 40 ns|40 ns step", "0 / 130", ICE),
                ("Passo de 5 ns|5 ns step", "118 / 130", RED),
            ],
            y=698,
            w=537,
        )
        f.tx("Ciclos acima de 100 V|Cycles above 100 V", 97, 627, 30, GRAY, a, 700)
    else:
        ends = (1, 41)
        ticks = [5, 10, 15, 20, 25, 30, 35, 40]
    v = Grafico(f, (770, 318, 1008, 450), ends, (0, 130)).grid(
        [0, 25, 50, 75, 100, 125],
        ticks,
        "Fio preto   /   V|Black lead   /   V",
        "ns",
        0,
    )
    if detail or both:
        p.line(v.x, v.Y(100), v.x + v.w, v.Y(100), GOLD, 2.6, a, dash=[12, 8])
    config = (
        [("aq5", RED, "Sem D11|No D11"), ("bq5", AQUA, "D11   /   100 V")]
        if both
        else [("aq230", ICE, "40 ns"), ("aq5", RED, "5 ns")]
    )
    for j, (id, col, tag) in enumerate(config[:1] if single else config):
        vals = d[id + "_inversa_V"]
        t = ramp(0.038 + j * 0.2, 0.865 + j * 0.085, f.u)
        if j == 0 and k == "passo5" or detail:
            t = 1.0
        v.plot(x, vals, col, mix(*ends, t), w=4.7, alpha=0.87 if not j else 1.0)
        b = a * ramp(x[vals.argmax()] - 2, x[vals.argmax()] + 1, mix(*ends, t))
        p.spark(v.X(x[vals.argmax()]), v.Y(vals.max()), col, b, 7.6)
        if not detail:
            txt = f.fmt(vals.max(), 2) + " V"
            if single:
                f.index(
                    "Passo máximo    /    40 ns|Maximum step    /    40 ns",
                    txt,
                    99,
                    393,
                    col,
                    b,
                    91,
                    552,
                    "RELTOL   4 × 10⁻⁴",
                )
            else:
                line = (
                    ""
                    if both
                    else (
                        "RELTOL   4 × 10⁻⁴"
                        if not j
                        else "RELTOL   5 × 10⁻⁵   •   +1 ps"
                    )
                )
                f.index(tag, txt, 99, 340 + 278 * j, col, b, 80, 552, line)
    if detail:
        t = mix(9, 18, f.q)
        v.marker(t)
        for name, col, _ in config:
            p.spark(v.X(t), v.Y(np.interp(t, x, d[name + "_inversa_V"])), col, a, 7)


def cap10(f):
    g = f.g
    k, a, _q, u = f.k, f.a, f.q, f.u
    if k == "marcaD":
        lente(
            f,
            "M03",
            (0.433, 0.387),
            143,
            1710,
            "D6   /   Inscrição|D6   /   Marking",
            "10T100",
            "Diodo de saída|Output diode",
            VIOLET,
            "Qual é o componente?|Which part is it?",
        )
    elif k == "catalogo":
        p = f.empty("Referência   /   LV10T100D|Reference   /   LV10T100D")
        f.title("O código bate. E as medidas?|The code matches. Does it fit?")
        for j, (cx, n, c, lbl, name, spacing) in enumerate(
            [
                (
                    556,
                    6.6,
                    VIOLET,
                    "Catálogo   /   TO-252|Catalog   /   TO-252",
                    "10T100",
                    4.58,
                ),
                (1391, 3.84, AQUA, "Fotos   /   D6|Photos   /   D6", "10T100", 1.88),
            ]
        ):
            show = a if not j else min(a, ease((f.dt - 0.57) / 0.61))
            sc = 72
            w = n * sc
            h = 226 if not j else 255
            p.halo(cx, 475, 415, c, 0.12 * show)
            p.ret(cx - w * 0.42, 358, w * 0.84, 138, HAZE, 0.92 * show, 7)
            for side in (-1, 1):
                x = cx + side * sc * spacing / 2
                p.ret(x - 21, 560, 42, 141 if j == 0 else 119, GRAY, show, 5)
                p.line(x, 677, x, 791, c, 2.3, show)
            p.ret(cx - w / 2, 392, w, h, INK, show, 8)
            p.ret(cx - w / 2, 392, w, h, c, show * 0.69, 8, 3)
            p.txt(name, cx, 527, 43, WHITE, show, "mono", "c")
            f.tx(lbl, cx, 314, 38, c, show, 700, "c")
            p.ruler(cx - spacing * sc / 2, 748, cx + spacing * sc / 2, 748, c, show)
            f.tx(
                "4,43–4,73 mm|4.43–4.73 mm" if j == 0 else "1,86–1,90 mm|1.86–1.90 mm",
                cx,
                849,
                48,
                WHITE,
                show,
                800,
                "c",
            )
        p.line(969, 304, 969, 839, HAZE, 1.4, 0.37 * a)
    elif k == "passoD":
        p, xy, sc = rear(f, "b08", 27.18, 28.58, 14.9, 0.682, 0.476, 0.94, shade=0.17)
        f.source = "Medidas em fotos   /   R09|Photo estimates   /   R09"
        f.keyline(
            "Passo   /   D6|Pitch   /   D6",
            "1,88 mm|1.88 mm",
            "Mediana em seis fotos|Median of six photos",
            AQUA,
            92,
            212,
            623,
        )
        # O intervalo abaixo vem da correlação entre as soldas, não das ilhas aproximadas do CAD.
        for i, (photo, dist) in enumerate(passos()):
            x = 98 + 294 * (i % 2)
            y = 540 + (i // 2) * 88
            b = min(a, ease((f.dt - 0.145 * i) / 0.48))
            p.txt(photo, x, y, 29, GRAY, b, "mono")
            p.txt(f.fmt(dist, 2), x + 98, y, 37, AQUA, b, 800)
        p.txt("mm", 99, 797, 28, GRAY, a, "mono")
        centers = [xy((27.25 + sign * 0.95, 30.01)) for sign in (-1, 1)]
        for x, y in centers:
            p.focusring(x, y, sc * 0.45, AQUA, a, f.t)
            p.line(x, y - 51, x, 192, AQUA, 2, a)
        p.ruler(centers[0][0], 231, centers[1][0], 231, AQUA, a)
        f.chip("08", 1761, 810, WHITE, a, 22)
    elif k == "familia":
        f.cam(
            "D6", 16, 11, -43, 0.651, 0.444, turn=57, tilt=-27, zoom=0.726, focus=0.33
        )
        f.shine("D6", VIOLET, 0.38, 0.4)
        p = f.paint("Invólucro provável|Likely package")
        f.keyline(
            "D6   /   10T100",
            "TO-277 ?",
            "Passo típico   /   1,84 mm|Typical pitch   /   1.84 mm",
            VIOLET,
            85,
            293,
            640,
        )
        f.chip(
            "Tensão nominal desconhecida|Voltage rating unknown",
            93,
            726,
            ORANGE,
            f.b,
            28,
        )
    elif k == "dx":
        lente(
            f,
            "M04",
            (0.519, 0.468),
            -35,
            1565,
            "D11   /   Inscrição|D11   /   Marking",
            "DX",
            "Supressor de picos?|Surge suppressor?",
            VIOLET,
            "Em paralelo com D6?|In parallel with D6?",
        )
    elif k == "antesD":
        f.cam(
            (-20.13, 10.35, -2.3),
            22,
            -28,
            -47,
            0.649,
            0.452,
            turn=51,
            zoom=0.735,
            tilt=-24,
            focus=0.19,
        )
        g.move("D11", (0, 0, -21 * ramp(0.13, 0.78, u)))
        g.glow("D6", VIOLET, 0.57, 0.46)
        p = f.paint("Simulação   /   D11 ausente|Simulation   /   D11 absent")
        f.keyline(
            "Sem D11|Without D11",
            "230 V",
            "Entrada   /   60 Hz|Input   /   60 Hz",
            VIOLET,
            106,
            238,
            570,
        )
        f.label("D6", "D6", 1755, 664, VIOLET)
        f.chip("L = 3,34 µH   •   150 pF|L = 3.34 µH   •   150 pF", 94, 710, GRAY, f.b)
    elif k in ("passo40", "passo5", "janela", "comD"):
        pico_diodo(f)
    elif k == "testeD":
        p = f.empty(
            "Simulação   /   230 V   •   5 ns|Simulation   /   230 V   •   5 ns"
        )
        f.title("O pico muda. E a média?|What happens to the average?")
        for j, (tag, col, v, avg) in enumerate(
            [
                ("Sem D11|No D11", RED, 114.42881, 22.002413),
                ("D11   /   100 V", AQUA, 108.2741, 22.002416),
            ]
        ):
            x = 134 + j * 881
            b = a * ease((f.dt - 0.25 * j) / 0.53)
            f.tx(tag, x, 341, 53, col, b, 700)
            f.index(
                "Pico reverso|Reverse peak", f.fmt(v, 2) + " V", x, 452, col, b, 81, 668
            )
            f.index(
                "Média   /   J3|Mean   /   J3",
                f.fmt(avg, 3) + " V",
                x,
                681,
                ICE,
                min(b, f.b),
                84,
                668,
            )
            p.line(x, 605, x + 679, 605, col, 3, b * 0.38)
        p.line(927, 272, 927, 828, GRAY, 1, 0.41 * a)
    else:
        raise KeyError(k)


def opto(f):
    g = f.g
    a = f.a
    g.only("OPTO")
    v = ramp(0.002, 0.366, f.u)
    g.move("OPTO/tampa", (0, 0, v * 6.1))
    g.move("OPTO/base", (0, 0, -v * 6.1))
    g.cam(
        (0, 0, 0.52),
        14 - 4.93 * v,
        23 - 37 * f.q,
        55 - 32 * v,
        0.501,
        0.461,
        0,
        70,
        0.066,
    )
    bright = ramp(0.15, 0.33, f.u) * (0.55 + 0.45 * f.s)
    g.glow("OPTO/emissor", AQUA, 0.39 * bright)
    g.glow("OPTO/sensor", GOLD, 0.35 * bright)
    p = f.paint("Corte ilustrativo   /   U8|Illustrative cutaway   /   U8")
    f.title("Realimentação por luz|Optical feedback", y=194)
    x0, y0 = g.proj((-1.09, 0, 0.54))
    x1, y1 = g.proj((1.09, 0, 0.54))
    p.halo(x0, y0, 143 + 61 * bright, AQUA, bright * 0.91)
    p.halo(x1, y1, 107, GOLD, bright * 0.82)
    for i in range(3):
        pts = [g.proj((-1.12, 0, 0.52)), g.proj((1.12, 0, 0.52 + 0.335 * (i - 1)))]
        p.fluxo(pts, f.t, AQUA, 0.86 * bright * a, 2.9, 105, 249)
    f.label((x0, y0), "LED", 145, 375, AQUA, "Emissor|Emitter", a=bright * a)
    f.label(
        (x1, y1),
        "Fototransistor|Phototransistor",
        1763,
        645,
        GOLD,
        "Receptor|Receiver",
        a=bright * a,
    )
    for i, (lbl, c) in enumerate(
        [("Luz|Light", AQUA), ("Corrente no sensor|Detector current", GOLD)]
    ):
        x = 153 + 885 * i
        f.tx(lbl, x, 774, 32, GRAY, a, 700)
        p.bar(x, 811, 553, 0.93 * bright if not i else 0.75 * bright, c, a, 10)


def realimentacao(f):
    p = f.empty("Malha proposta|Proposed loop")
    up = f.k == "malha"
    a = f.a
    f.title(
        "Se a saída sobe…|When the output rises…"
        if up
        else "Se a saída cai…|When the output drops…"
    )
    seq = [
        ("Saída|Output", "22 V", AQUA, up),
        ("Luz|Light", "U8", GOLD, up),
        ("Energia por pulso|Pulse energy", "XQ1", ORANGE, not up),
    ]
    for j, (name, ref, c, grow) in enumerate(seq):
        x = 123 + j * 580
        v = ramp(0.052 + 0.241 * j, 0.284 + 0.24 * j, f.u)
        b = ease((f.dt - j * 0.153) / 0.55) * a
        p.cap(ref, x, 335, 406, c, b, 29)
        f.tx(name, x, 414, 42, WHITE, b, 800, maxw=456)
        for i in range(5):
            xx = x + 59 * i
            h = 97 + (1 if grow else -1) * v * 66 * i / 4
            p.ret(xx, 654 - h, 36, h, c, b * (0.46 + 0.126 * i), 6)
            if j == 1:
                p.halo(xx + 18, 655 - h, 56, c, b * h / 345)
        y, y2 = (629, 494) if grow else (494, 629)
        p.arrowline(x + 357, y, x + 357, mix(y, y2, v), c, b * v, 6, 16)
        if j < 2:
            p.fluxo([(x + 429, 535), (x + 537, 535)], f.t, c, a * v, 3, 56, 98)
            p.arrow(x + 537, 535, 0, c, a * v, 14)
    p.fluxo(
        [(1493, 715), (1493, 821), (306, 821), (306, 715)], f.t, ICE, f.b, 3.5, 93, 201
    )
    p.arrow(306, 715, -pi / 2, ICE, f.b, 16)
    f.chip("Realimentação negativa|Negative feedback", 651, 833, WHITE, f.b, 31)


@lru_cache(1)
def divisores():
    with (DATA / "fabricante/resultados/comparacao.csv").open() as src:
        return {row["caso"]: row for row in csv.DictReader(src, delimiter=";")}


def cap11(f):
    g = f.g
    k, a, q, _u = f.k, f.a, f.q, f.u
    if k == "faixa":
        p, xy, sc = rear(f, "b07", 26.8, 37.4, 58, 0.497, 0.456, 0.86, (1.2, 0.6), 0.24)
        f.source = "Foto 07   /   Verso|Photo 07   /   Back"
        y = xy((0, 38.1))[1]
        x = xy((42.5, 39.4))[0]
        p.grad(0, 0, 1920, y, [(0, ORANGE, 0.23), (1, ORANGE, 0.03)], True)
        p.grad(0, y, 1920, 1080 - y, [(0, AQUA, 0.02), (1, AQUA, 0.22)], True)
        p.ret(0, y - 2.72 * sc, x, 5.44 * sc, NAVY, 0.47 * a)
        for m in (-1, 1):
            p.line(
                0,
                y + 2.72 * sc * m,
                x,
                y + 2.72 * sc * m,
                GOLD,
                3.3,
                a,
                ease(f.u * 1.48),
                [10, 13],
            )
        f.chip("Primário|Primary", 653, 224, ORANGE, a, 34)
        f.chip("Secundário|Secondary", 653, 767, AQUA, a, 34)
        f.chip("Separação aparente|Apparent gap", 657, y + 10, WHITE, f.b, 29)
    elif k == "barreira":
        f.cam(
            (-27, -0.4, -1.82),
            133,
            4,
            -66,
            0.553,
            0.453,
            turn=-12,
            zoom=0.858,
            tilt=-17,
            focus=0.072,
        )
        f.shine("U4", ORANGE, 0.85, 0.45)
        g.glow("U7 U8", AQUA, 0.66)
        p = f.paint(HYP)
        f.label("U4", "Primário|Primary", 181, 226, ORANGE, "HOT")
        f.label("T1.A", "Secundário|Secondary", 1735, 729, AQUA, "SEC")
        f.chip("HOT   ≠   SEC", 134, 797, GOLD, f.b, 36)
    elif k == "disco":
        f.cam(
            "C17",
            47,
            173,
            53,
            0.667,
            0.441,
            turn=41,
            zoom=0.731,
            tilt=-19,
            focus=0.24,
            z=6,
        )
        f.shine("C17", BLUE, 0.39, 0.33)
        p = f.paint("Identificação parcial|Partial identification")
        f.keyline(
            "C17",
            "Capacitor?|Capacitor?",
            "Classe ilegível|Rating unreadable",
            ICE,
            82,
            224,
            647,
        )
        p.line(113, 602, 337, 602, ORANGE, 4, a)
        p.line(360, 602, 600, 602, AQUA, 4, a)
        for x in (337, 360):
            p.line(x, 535, x, 669, WHITE, 6, a)
        p.txt("HOT", 112, 690, 34, ORANGE, a, "mono")
        p.txt("SEC", 602, 690, 34, AQUA, a, "mono", "r")
        f.label("C17", "C17", 1786, 652, ICE)
    elif k == "opto":
        f.cam(
            "U8", 25, 10, -46, 0.693, 0.45, turn=-47, zoom=0.671, tilt=-17, focus=0.45
        )
        f.shine("U8", AQUA, 0.26, 0.4)
        p = f.paint("Modelo 3D + M02|3D model + M02")
        f.screen(
            "M02", 95, 183, 608, 543, (0.5, 0.471, 1.021 + 0.173 * q), "M02   /   1008"
        )
        f.label("U8", "U8", 1713, 696, AQUA, "Optoacoplador|Optocoupler")
        f.tx("1008", 97, 809, 55, WHITE, f.b, "mono")
    elif k == "luz":
        opto(f)
    elif k == "divisor":
        f.cam(
            (-42.6, 9.6, -2.5),
            17,
            0,
            -71,
            0.694,
            0.442,
            turn=38,
            zoom=0.788,
            tilt=23,
            focus=0.24,
        )
        f.shine("R41 R42", GOLD, 0.71, 0.42)
        g.glow("U7", AQUA, 0.31)
        p = f.paint(HYP)
        f.keyline("R42 + R41", "Divisor|Divider", "", GOLD, 84, 200, 604)
        p.line(250, 389, 250, 790, GRAY, 2.2, a * 0.47)
        for i, (name, yy) in enumerate([("R42", 427), ("R41", 639)]):
            p.trace(resistor(250, yy, 128, 4, 27), GOLD, 4.2, a)
            p.txt(name, 167, yy + 76, 29, GOLD, a, "mono", "r")
        for y, tag, c in [(389, "22 V", WHITE), (590, "REF", AQUA), (790, "SEC", GRAY)]:
            p.dot(250, y, 7, c, a)
            p.line(250, y, 415, y, c, 3, a)
            p.txt(tag, 447, y + 12, 33, c, a, "mono")
        f.label("R42", "R42", 1784, 373, GOLD)
        f.label("R41", "R41", 1745, 731, GOLD, a=f.b)
    elif k == "ref":
        lente(
            f,
            "M06",
            (0.236, 0.554),
            64,
            2460,
            "U7   /   T4A3",
            "2,5 V|2.5 V",
            "Referência ajustável|Adjustable reference",
            AQUA,
            "TL432AI   ?",
        )
    elif k in ("malha", "oposto"):
        realimentacao(f)
    elif k == "amostra":
        f.cam(
            "L7", 39, 24, -52, 0.592, 0.459, turn=-51, zoom=0.731, tilt=-26, focus=0.26
        )
        g.glow("L7", AQUA, 0.57, 0.37)
        p = f.paint("Duas hipóteses|Two possibilities")
        f.label("L7", "L7", 1669, 287, AQUA, "1R0")
        f.label("L7.1", "Antes?|Before?", 154, 381, ORANGE, "V22_BR")
        f.label("L7.2", "Depois?|After?", 1716, 683, ICE, "V22_F", a=f.b)
        f.foot("R42", "Qual é o ponto de amostragem?|Where is the output sensed?")
    elif k == "duplaref":
        p = f.empty("Simulação   /   127 V|Simulation   /   127 V")
        f.title(
            "Mesma tensão nominal, sinais diferentes|Same nominal voltage, different signals"
        )
        for j, id in enumerate(("preb", "pos")):
            d = divisores()[id]
            x = 123 + 881 * j
            c = ORANGE if not j else AQUA
            lbl = "Antes de L7|Before L7" if not j else "Depois de L7|After L7"
            f.tx(lbl, x, 330, 48, c, a, 800)
            p.txt(
                "R42   " + f.fmt(float(d["R42_ohm"]) * 1e-3, 2) + " kΩ",
                x,
                400,
                35,
                GRAY,
                a,
                "mono",
            )
            f.index(
                "Média   /   J3|Average   /   J3",
                f.fmt(float(d["V22_conector"]), 3) + " V",
                x,
                502,
                c,
                a,
                73,
                718,
            )
            f.index(
                "Ondulação em REF|Ripple at REF",
                f.fmt(float(d["V_REF_pp"]) * 1000, 2) + " mVpp",
                x,
                711,
                c,
                f.b,
                67,
                693,
            )
            p.line(x, 635, x + 686, 635, c, 3, a * 0.49)
        p.line(936, 274, 936, 829, GRAY, 1.3, a * 0.34)
    elif k == "oculta":
        p, xy, sc = rear(
            f, "b08", 7.37, 30.22, 13.72, 0.57, 0.493, 0.796, (0.068, -0.12), 0.171
        )
        f.source = "Foto 08   /   Pista parcial|Photo 08   /   Partial trace"
        for r, x, y, c in [
            ("R42", 147, 683, AQUA),
            ("R46", 154, 307, GOLD),
            ("R39", 1761, 337, ORANGE),
        ]:
            pos = xy((PECAS[r]["x"], PECAS[r]["y"]))
            p.focusring(*pos, sc * 0.732, c, a, f.t)
            f.label(pos, r, x, y, c)
        f.chip("Destino de R42   ?|R42 connection   ?", 101, 826, WHITE, f.b)
    else:
        raise KeyError(k)


def boost(f):
    """Caminhos equivalentes do elevador síncrono. Muda de estado em corte comum às locuções."""
    k, a = f.k, f.a
    fault = k == "curto"
    low = k in ("baixo", "sustenta")
    ts = 1.0 if k == "adicao" else ramp(-0.35, 0.29, f.word) if k == "alto" else 0.0
    ls = 1.0 if low or fault else 0.0
    if fault:
        ts = 1.0
    p = f.empty(
        "Cenário de falha|Fault scenario"
        if fault
        else "Circuito simplificado|Simplified circuit"
    )
    f.title(
        {
            "baixo": "01   /   A corrente cresce|01   /   Current rises",
            "sustenta": "01   /   A saída usa a reserva|01   /   Stored energy feeds the load",
            "alto": "02   /   A corrente continua|02   /   Current keeps flowing",
            "adicao": "02   /   As tensões se somam|02   /   The voltages add",
            "curto": "Condução simultânea|Simultaneous conduction",
        }[k]
    )
    c = AQUA if low else BLUE if not fault else RED
    pts = [(203, 479), (375, 479), *indutor(375, 479, 361, 6), (930, 479)]
    p.trace(pts, GRAY, 4, a)
    p.trace([(930, 479), (1013, 479)], GRAY, 4, a)
    p.trace(
        [
            (1183, 479),
            (1772, 479),
            (1772, 544),
            *resistor(1772, 544, 198, 4, 23),
            (1772, 802),
            (203, 802),
        ],
        GRAY,
        4,
        a,
    )
    capacitancia(p, 1422, 640.5, 323, GRAY, a, 58)
    p.line(203, 479, 203, 583, GRAY, 4, a)
    p.line(203, 702, 203, 802, GRAY, 4, a)
    p.dot(203, 642, 59, GRAY, a, 4)
    for s, y in [("+", 629), ("−", 679)]:
        p.txt(s, 203, y, 40, WHITE, a, 800, "c")
    p.line(930, 479, 930, 556, GRAY, 4, a)
    p.line(930, 715, 930, 802, GRAY, 4, a)
    lo = RED if fault else AQUA if low else GRAY
    hi = RED if fault else BLUE if ts > 0.5 else GRAY
    chave(p, 930, 556, ls, lo, pi / 2, 159, a)
    chave(p, 1013, 479, ts, hi, 0, 170, a)
    for x, y in [(930, 479), (930, 802), (1422, 479), (1422, 802)]:
        p.dot(x, y, 8, WHITE, a)
    p.txt("PQ16", 1091, 295, 37, hi, a, 800, "c")
    p.txt("PQ17", 846, 644, 37, lo, a, 800, "r")
    p.txt("22 V", 204, 414, 42, WHITE, a, 800, "c")
    p.txt("54 V", 1771, 414, 43, WHITE, a, 800, "c")
    p.txt("XL2", 554, 350, 37, GOLD, a, 800, "c")
    p.txt("SW", 919, 404, 28, GRAY, a, "mono", "c")
    f.tx("Carga|Load", 1641, 657, 33, GRAY, a, 700, "r")
    if fault:
        p.fluxo(
            [
                (1422, 619),
                (1422, 479),
                (930, 479),
                (930, 802),
                (1422, 802),
                (1422, 664),
            ],
            f.t,
            RED,
            a,
            6.5,
            64,
            492,
        )
        p.halo(929, 480, 175, RED, a * (0.42 + 0.21 * sin(f.dt * 4)))
        return
    p.fluxo(pts, f.t, c, a, 5, 86, 197)
    if low:
        p.fluxo([(930, 479), (930, 802), (203, 802), (203, 707)], f.t, c, a, 5, 86, 198)
    else:
        # Durante o intervalo morto a corrente passa pelo caminho do diodo intrínseco.
        dead = 1 - ts
        if dead > 0.002:
            p.trace(
                [(996, 479), (996, 343), (1199, 343), (1199, 479)], GOLD, 3, a * dead
            )
            diodo(p, 1098, 343, 0, 23, GOLD, a * dead)
        path = [
            (930, 479),
            (996, 479),
            (996, 343),
            (1199, 343),
            (1199, 479),
            (1422, 479),
        ]
        p.fluxo(path, f.t, GOLD, a * dead, 4.5, 76, 177)
        p.fluxo([(930, 479), (1422, 479)], f.t, c, a * ts, 5, 86, 199)
        p.fluxo([(1422, 802), (203, 802), (203, 708)], f.t, c, a, 5, 86, 209)
    path = [
        (1422, 479),
        (1772, 479),
        (1772, 544),
        *resistor(1772, 544, 198, 4, 23),
        (1772, 802),
        (1422, 802),
    ]
    p.fluxo(path, f.t, BLUE, a, 5, 78, 147)
    p.fluxo([(1422, 621), (1422, 479)], f.t, BLUE, a, 4.6, 66, 118, reverse=not low)
    p.fluxo([(1422, 802), (1422, 661)], f.t, BLUE, a, 4.6, 66, 118, reverse=not low)
    p.fluxo([(203, 579), (203, 479)], f.t, c, a, 4.9, 58, 129)
    if k == "sustenta":
        p.focusring(1422, 639, 83, AQUA, a, f.t)
        p.arrowline(1311, 705, 1311, 567, BLUE, a, 5, 16)
    if k == "adicao":
        p.txt("22 V   +   32 V   =   54 V", 341, 674, 39, WHITE, a, 800, "l", 478)
        for x, sign in [(363, "−"), (758, "+")]:
            p.txt(sign, x, 422, 39, GOLD, a, 800, "c")
    elif k in ("baixo", "alto"):
        v = Grafico(f, (348, 610, 298, 127), (0, 1), (0.85, 1.61)).grid(
            [], [], "I", c=c
        )
        v.plot(
            [0, 1],
            [1.03, 1.46] if low else [1.46, 1.03],
            c,
            ramp(0.075, 0.93, f.u),
            w=5.1,
        )


def cap12(f):
    from abertura import aparelho

    k, a, q, u = f.k, f.a, f.q, f.u
    g = f.g
    if k == "bifurca":
        p = f.empty("Fluxo funcional|Functional diagram")
        f.title("Dois caminhos a partir de 22 V|Two paths from 22 V")
        p.cap("T1  /  D6", 107, 494, 510, AQUA, a, 29)
        p.txt("22 V", 98, 633, 106, WHITE, a, 800)
        p.fluxo([(432, 559), (740, 559)], f.t, AQUA, a, 6)
        p.dot(740, 559, 9, WHITE, a)
        for j, (c, y, tag, voltage) in enumerate(
            [(AQUA, 362, "L7  /  J3", "22 V"), (BLUE, 749, "XL2  /  XJ2", "54 V")]
        ):
            t = ramp(0.104 + 0.292 * j, 0.519 + 0.29 * j, u)
            z = 1 if j else -1
            paths = [
                (740, 560),
                (740, 559 + 114 * z),
                *bezier((740, 559 + 114 * z), (740, y), (791, y), (829, y)),
                (1368, y),
            ]
            p.fluxo(paths, f.t, c, a, 5.4, 92, 231, t)
            p.arrow(1368, y, 0, c, t * a, 18)
            f.tx(
                "Filtro|Filter" if not j else "Elevador|Boost converter",
                1005,
                y - 56,
                34,
                c,
                t * a,
                700,
                "c",
            )
            p.txt(tag, 1463, y - 49, 29, c, t * a, "mono")
            p.txt(voltage, 1459, y + 53, 80, WHITE, t * a, 800)
    elif k == "j3":
        g.cam(
            (-0.27, 26.6, 7.3),
            112 - 25 * q,
            -13 + 15 * q,
            60 - 33 * q,
            0.536,
            0.464,
            0,
            63,
            0.127,
        )
        f.shine("XC4 XC3 J3", AQUA, 0.63, 0.47)
        p = f.paint("Caminho funcional|Functional path")
        f.path(
            ["XC4", (-27.0, 32.0, 12.8), (-20.0, 35.1, 11.0), (18.0, 35.1, 8.8), "J3"],
            AQUA,
            a,
            ease(f.u * 1.36),
            5,
            193,
            space=108,
            dash=[13, 9],
        )
        f.label("J3", "J3", 1757, 234, AQUA, "22 V")
        f.foot("L7   /   L9   /   L6", "Filtro de saída|Output filter")
    elif k == "pu":
        v = ramp(0.131, 0.78, u)
        target = (3.0, 25.9 + 3.9 * v, 3.5 - 5.84 * v)
        g.cam(
            target,
            94 - 60 * q,
            22 - 47 * q,
            69 - 142 * v,
            0.56,
            0.457,
            -11 + 16 * q,
            72,
            0.124,
        )
        g.glow("PU1", BLUE, 0.497, 0.547)
        p = f.paint(MODEL)
        f.foot("02   /   PU1", "A segunda etapa|The second stage")
        if v > 0.82:
            f.label("PU1", "PU1", 1663, 264, BLUE, a=a * ramp(0.82, 1, v))
    elif k == "lm":
        lente(
            f,
            "M05",
            (0.526, 0.466),
            137,
            1760,
            "PU1   /   Texas Instruments",
            "LM5121",
            "Elevador síncrono|Synchronous boost",
            BLUE,
            "TSSOP   /   20",
        )
    elif k == "poe":
        f.cam(
            "XJ2",
            56,
            -35,
            51,
            0.675,
            0.432,
            turn=43,
            zoom=0.731,
            tilt=-24,
            focus=0.17,
            z=4.66,
        )
        f.shine("XJ2", BLUE, 0.72, 0.379)
        p = f.paint("R09   /   Especificação do UDR|R09   /   UDR specification")
        f.keyline("XJ2   /   PoE", "54 V", "Power over Ethernet", BLUE, 123, 244, 637)
        f.chip("44–57 V   /   PoE", 96, 702, ICE, f.b, 32)
        f.label("XJ2", "XJ2", 1775, 255, BLUE)
    elif k == "negocia":
        aparelho(f, True)
        f.keyline(
            "Dream Router   /   PoE",
            "Detecção|Detection",
            "Eletrônica das portas|Port electronics",
            BLUE,
            87,
            249,
            586,
        )
        f.chip("LAN 3  +  LAN 4", 95, 691, WHITE, f.b)
    elif k == "trio":
        f.cam(
            (2.5, 23.5, 4.91), 74, -11, 59, 0.651, 0.452, turn=23, tilt=25, focus=0.092
        )
        f.shine("PQ9 PQ17 PQ16", BLUE, 0.658, 0.52)
        g.glow("XL2", GOLD, 0.27)
        p = f.paint("Modelo 3D + M08|3D model + M08")
        f.screen("M08", 84, 224, 569, 483, (0.5, 0.5, 1.033), "M08   /   B030   N10R")
        f.label("PQ17", "PQ17", 1754, 255, AQUA, "B030")
        f.label("PQ16", "PQ16", 1771, 678, AQUA, "B030", a=f.b)
        f.label("PQ9", "PQ9", 759, 791, BLUE, "D011")
    elif k == "serie":
        f.cam(
            "PQ9", 31, 172, 69, 0.666, 0.461, turn=31, tilt=17, zoom=0.733, focus=0.31
        )
        f.shine("PQ9", AQUA, 0.52, 0.41)
        p = f.paint("Modelo 3D + M09|3D model + M09")
        f.screen(
            "M09",
            94,
            203,
            582,
            491,
            (0.51, 0.52, 1.08 + 0.21 * q),
            "M09   /   D011   N10R",
            AQUA,
            a,
            180,
        )
        f.label("PQ9", "PQ9", 1748, 704, AQUA, "Desconexão provável|Likely disconnect")
        f.chip("KWD011N10RH8   ?", 105, 786, AQUA, f.b)
    elif k == "h8":
        g.only("PQ17")
        ref = xyz("PQ17", 0.626)
        g.cam(ref, 17.34 - 4.7 * q, 6 - 51 * q, 54 + 24 * q, 0.669, 0.46, -5, 72, 0.134)
        v = ramp(0.082, 0.735, u)
        g.move("PQ17", angles=(0, 180 * v, 8 * v), pivot=ref)
        p = f.paint("Encapsulamento proposto|Proposed package")
        f.keyline("PQ17    /    H8", "DFN", "5 × 6 mm", ICE, 107, 264, 644, False)
        f.chip("MTB030N10RH8   ?", 95, 693, BLUE, f.b, 33)
        mat = g.params[g.ids["PQ17"][0], :3, :]
        pt = mat[:, :3] @ (xyz("PQ17", 0.111) + [0, -0.76, 0]) + mat[:, 3]
        f.label(pt, "Dreno|Drain", 1732, 302, GOLD, "5–8", a=a * ramp(0.657, 0.832, u))
    elif k in ("baixo", "sustenta", "alto", "adicao"):
        boost(f)
    else:
        raise KeyError(k)
