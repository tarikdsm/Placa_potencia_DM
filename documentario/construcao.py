"""O laminado, a montagem e o filtro de rede em detalhe."""

from math import pi, sin

import numpy as np
from cinema import (
    AQUA,
    BLUE,
    GOLD,
    GRAY,
    HYP,
    ICE,
    LAY,
    MICRO,
    MODEL,
    NAVY,
    ORANGE,
    PECAS,
    RED,
    WHITE,
    Grafico,
    arco,
    clamp,
    ease,
    mix,
    ramp,
)

# isort: split
from grafia import capacitancia, girada, indutor, rear, rotas


def macrofoto(f, photos, head):
    """Painéis ópticos. O ângulo só corrige a posição de leitura."""
    from arte import RECT, sk

    p = f.empty(MICRO)
    f.title(head, y=183, sz=59)
    for i, (im, crop, angle, txt, sub, col) in enumerate(photos):
        x, y, w, h = 97 + i * 888, 251, 839, 413
        a = min(f.a, ease((f.dt - 0.22 * i) / 0.56))
        p.c.save()
        p.c.clipRect(RECT(x, y, w, h))
        p.ret(x, y, w, h, NAVY)
        u, v, z = crop
        if im in {"M13", "M14"}:
            # Somente na projeção em vídeo, para ler as letras sob a sombra da fita.
            gain = sk.ColorFilters.Matrix(
                [
                    1.64,
                    0,
                    0,
                    0,
                    -0.022,
                    0,
                    1.64,
                    0,
                    0,
                    -0.022,
                    0,
                    0,
                    1.64,
                    0,
                    -0.022,
                    0,
                    0,
                    0,
                    1,
                    0,
                ]
            )
            p.c.translate(x + w / 2, y + h / 2)
            p.c.rotate(angle)
            p.c.saveLayer(None, sk.Paint(ColorFilter=gain))
            size = w * (z + 0.093 * f.q)
            p.photo(im, -size * u, -0.75 * size * v, size, 0.75 * size, a=a)
            p.c.restore()
        elif angle % 180:
            # Mantém o centro da foto dentro do recorte em movimento.
            girada(
                p,
                im,
                x - 0.115 * w,
                y - 0.34 * h,
                1.23 * w,
                1.68 * h,
                u,
                v,
                z + 0.069 * f.q,
                angle,
                k=a,
            )
        else:
            girada(p, im, x, y, w, h, u, v, z + 0.092 * f.q, angle, k=a)
        p.c.restore()
        p.ret(x, y, w, h, col, a * 0.45, 0, 2)
        f.chip(im, x + 19, y + 53, col, a, 23)
        p.line(x, 698, x + 61, 698, col, 5, a)
        f.tx(txt, x, 769, 59, WHITE, a, 800, maxw=817)
        f.tx(sub, x, 831, 32, col, a, 600, maxw=812)


def cap3(f):
    g = f.g
    k, a, q, u, t = f.k, f.a, f.q, f.u, f.t
    if k in ("laminado", "cobre", "mascara"):
        if k == "laminado":
            g.only("PCI/base")
            f.cam(
                (0, 0, 0),
                191,
                -29,
                31,
                0.627,
                0.46,
                turn=31,
                zoom=0.869,
                tilt=29,
                focus=0.042,
            )
            g.scan = 1.6 * q - 0.32
            p = f.paint(MODEL)
            f.keyline(
                "01   /   Estrutura|01   /   Structure",
                "Laminado|Laminate",
                "Base isolante|Insulating core",
                GOLD,
                79,
                305,
                611,
            )
            f.label(
                (27, -34, -0.7),
                "1,6 mm|1.6 mm",
                1748,
                764,
                GOLD,
                "Modelo R09|R09 model",
                a=f.b,
            )
        elif k == "cobre":
            f.cam(
                (0, 0, 0),
                157,
                -13,
                -52,
                0.534,
                0.446,
                turn=27,
                zoom=0.894,
                tilt=-25,
                focus=0.018,
            )
            g.only("PCI/base PCI/face_B PCI/furos_B")
            g.move("PCI/face_B PCI/furos_B", (0, 0, -16 * (1 - ramp(0.05, 0.66, u))))
            g.glow(":trilha :ilha :ouro", "ff9041", 1.1, 0.46)
            g.scan = 1.37 * q - 0.177
            p = f.paint("R09   /   Traçado proposto|R09   /   Proposed routing")
            rotas(f, "DRENO AC_X AC_Y BUS CLAMP", GOLD, ease(u / 0.82), a, "B", True)
            f.foot(
                "02   /   Cobre|02   /   Copper",
                "Pistas e áreas de distribuição|Traces and copper pours",
                GOLD,
            )
        else:
            f.cam(
                (1.8, 29.8, -1.72),
                37,
                16,
                -67,
                0.64,
                0.456,
                turn=-24,
                zoom=0.71,
                tilt=-9,
                focus=0.44,
            )
            g.only("PCI Terminais")
            g.glow(":mascara", AQUA, 0.22, 0.57)
            g.glow("Terminais", GOLD, 0.35)
            p = f.paint(MODEL)
            f.keyline(
                "03   /   Superfície|03   /   Surface",
                "Máscara\nde solda|Solder\nmask",
                "Ilhas expostas|Exposed pads",
                AQUA,
                93,
                274,
                617,
            )
            f.label("PU1.10", "PU1", 1695, 706, GOLD, "Ilha metálica|Metal pad", a=f.b)
    elif k == "via":
        g.only("VIA")
        f.cam(
            (0, 0, 0), 6.85, -7, 19, 0.621, 0.455, turn=32, zoom=0.76, tilt=-23, focus=0
        )
        g.glow("VIA/parede", ORANGE, 0.5 + 0.32 * f.s, 0.92)
        p = f.paint("Corte ilustrativo|Illustrative section")
        f.keyline(
            "Camadas|Layers",
            "Via",
            "Furo metalizado|Plated hole",
            ORANGE,
            100,
            272,
            459,
        )
        f.label((0.336, 0.06, 0.19), "Cobre|Copper", 1768, 400, ORANGE, a=f.b)
        path = [
            (2.33, 0.063, 0.83),
            (0.388, 0.07, 0.83),
            (0.343, 0.052, 0.785),
            (0.343, 0.052, -0.797),
            (0.24, 0.28, -0.845),
            (-0.316, 0.19, -0.849),
            (-2.22, 0.073, -0.842),
        ]
        f.path(path, ORANGE, f.b, ease(f.word / 1.34), w=4)
    elif k == "smd":
        f.cam(
            (2, 26.5, -1.72),
            34,
            -13,
            -44,
            0.58,
            0.44,
            turn=22,
            zoom=0.85,
            tilt=-14,
            focus=0.23,
        )
        for j, ref in enumerate(
            ("PU1", "PR32", "PR30", "PD16", "PD15", "XSM10", "PR31", "XSM11", "PC18")
        ):
            g.move(
                ref, (0, 0, -(1 - ramp(0.006 + j * 0.053, 0.48 + j * 0.052, u)) * 5.38)
            )
        f.shine("PU1 PR32 PD16", GOLD, 0.39, 0.52)
        p = f.paint("Montagem em 3D|3D assembly")
        f.label("PU1", "CI|IC", 144, 284, GOLD, "PU1")
        f.label(
            "PD16",
            "Diodo|Diode",
            1754,
            371,
            ICE,
            "PD16",
            a=min(a, ease((f.dt - 0.96) / 0.61)),
        )
        f.label("PR32", "Resistor", 1732, 731, ORANGE, "PR32", a=f.b)
        f.chip("SMD", 88, 802)
    elif k in ("pasta", "forno"):
        if k == "pasta":
            g.only(
                "SMT/substrato SMT/estencil SMT/rodo SMT/resistor SMT/bico SMT/pasta1 SMT/pasta-1"
            )
            rs = 1 - ramp(0.02, 0.465, u)
            g.move(
                "SMT/rodo", (-3.17 + 6.87 * (1 - rs), 0, 5.5 * ramp(0.447, 0.624, u))
            )
            g.move("SMT/estencil", (0, 0, 5.55 * ramp(0.44, 0.609, u)))
            g.move("SMT/resistor", (0, 0, 6.29 * (1 - ramp(0.54, 0.808, u))))
            g.move(
                "SMT/bico",
                (0, 0, 6.29 * (1 - ramp(0.54, 0.808, u)) + 5 * ramp(0.836, 0.991, u)),
            )
            f.cam(
                (0, 0, 0.38),
                10,
                14,
                55,
                0.638,
                0.47,
                turn=21,
                zoom=0.727,
                tilt=-42,
                focus=0.15,
            )
            p = f.paint(LAY)
            if u < 0.53:
                f.keyline(
                    "01   /   SMD",
                    "Pasta\nde solda|Solder\npaste",
                    "Impressão por estêncil|Stencil printing",
                    GOLD,
                    81,
                    287,
                    589,
                    a=a * (1 - ramp(0.426, 0.52, u)),
                )
            else:
                f.keyline(
                    "02   /   SMD",
                    "Posicionamento|Placement",
                    "Pick and place",
                    GOLD,
                    80,
                    317,
                    654,
                    a=a * ramp(0.53, 0.615, u),
                )
        else:
            g.only("SMT/substrato SMT/resistor SMT/pasta1 SMT/pasta-1 SMT/solda")
            melt = ramp(0.235, 0.622, u)
            for d in (-1, 1):
                g.move(
                    "SMT/pasta" + str(d),
                    (0, 0, -0.078 * melt),
                    size=max(0.001, 1 - 0.98 * melt),
                    pivot=(d * 1.58, 0, 0.079),
                )
            g.move("SMT/solda", (0, 0, -0.65 * (1 - melt)))
            hot = ramp(0.03, 0.38, u) * (1 - ramp(0.52, 0.905, u))
            g.glow("SMT/solda SMT/pasta1 SMT/pasta-1", ORANGE, 0.894 * hot + 0.095)
            f.cam(
                (0, 0, 0.42),
                7.54,
                29,
                18,
                0.633,
                0.454,
                turn=-44,
                zoom=0.851,
                tilt=12,
                focus=0.083,
            )
            p = f.paint(LAY)
            p.halo(1260, 629, 620, ORANGE, 0.24 * hot)
            f.keyline(
                "03   /   SMD",
                "Refusão|Reflow",
                "Aquecimento e resfriamento|Heating and cooling",
                ORANGE,
                89,
                274,
                615,
            )
            f.label((1.82, -0.6, 0.213), "Junta|Solder joint", 1780, 803, GOLD, a=f.b)
            x = np.linspace(100, 626, 174)
            y = np.interp(
                x,
                [100, 185, 297, 340, 391, 460, 581, 626],
                [770, 671, 658, 578, 560, 668, 759, 768],
            )
            j = max(2, round(len(x) * u))
            p.trace(np.column_stack([x, y]), WHITE, 2, a * 0.38)
            p.trace(np.column_stack([x, y])[:j], ORANGE, 4, a)
            p.spark(x[j - 1], y[j - 1], ORANGE, a, 6.3)
    elif k == "tht":
        f.cam(
            (-0.3 - 29.6, -14.0, -1.68),
            33,
            -4,
            -56,
            0.597,
            0.443,
            turn=24,
            zoom=0.84,
            tilt=-28,
            focus=0.28,
        )
        g.move("T1", (0, 0, 5.42 * (1 - ramp(0.01, 0.50, u))))
        g.glow("Terminais/solda_T1", GOLD, 0.75, 0.46)
        p = f.paint(MODEL)
        f.foot(
            "T1   /   Montagem convencional|T1   /   Through hole",
            "Pinos passantes|Through-hole pins",
        )
        for j, pad in enumerate(("T1.1", "T1.2", "T1.3", "T1.5")):
            x, y = g.point(pad)
            p.focusring(
                x, y, 49, GOLD, min(a, ease((f.dt - 0.3 - j * 0.41) / 0.44)), t + j
            )
    elif k == "cola":
        f.cam(
            (24.1, -11.35, 7),
            73,
            -9,
            55,
            0.657,
            0.484,
            turn=31,
            zoom=0.78,
            tilt=-23,
            focus=0.116,
        )
        f.shine("Fixacao", GOLD, 0.75, 0.49)
        p = f.paint("Modelo 3D + foto 05|3D model + photo 05")
        f.screen(5, 90, 218, 620, 495, (0.411, 0.476, 1.306 + 0.15 * q), "05", a=a)
        f.chip("Adesivo|Adhesive", 88, 793, GOLD, f.b, 34)
    elif k == "vazio":
        p, xy, sc = rear(f, "b08", 17.48, 30, 23, 0.641, 0.454, 0.85, shade=0.18)
        f.source = "Foto 08   /   Verso|Photo 08   /   Back"
        f.keyline(
            "U9", "8 ilhas|8 pads", "Sem componente|Unpopulated", GOLD, 93, 321, 567
        )
        for j in range(8):
            p.focusring(
                *xy("U9." + str(j + 1)),
                sc * 0.415,
                GOLD,
                min(a, ease((f.dt - 0.24 * j) / 0.41)),
                t + 0.31 * j,
            )
    else:
        assert k == "montagem"
        f.cam(
            (0, 0, 5),
            211,
            -13,
            43,
            0.636,
            0.477,
            turn=29,
            zoom=0.90,
            tilt=14,
            focus=0.023,
        )
        for ref, item in PECAS.items():
            if ref not in g.ids:
                continue
            delay = (item["x"] + item["y"] * 0.45) / 211
            s = ramp(delay, 0.372 + delay, u)
            g.move(ref, (0, 0, (47 if item["face"] == "F" else -31) * (1 - s)))
            if s < 0.001:
                g.hide(ref)
        g.move("Fixacao", (0, 0, 55 * (1 - ramp(0.62, 0.88, u))))
        p = f.paint("Sequência ilustrativa|Illustrative sequence")
        f.keyline(
            "Inventário   /   R09|Inventory   /   R09",
            "106",
            "Componentes montados|Fitted components",
            GOLD,
            155,
            266,
            574,
        )
        f.chip("119 posições|119 positions", 85, 692, WHITE, f.b, 32)


def comum(f):
    p = f.empty("Fluxo no núcleo|Flux in the core")
    a, _u, k = f.a, f.u, f.k
    cm = k == "comum"
    c = GOLD if cm else AQUA
    f.title(
        "Ruído de modo comum|Common-mode noise"
        if cm
        else "Corrente de carga|Load current",
        y=213,
        sz=73,
        c=c,
    )
    # Os dois lados do enrolamento partilham um núcleo toroidal.
    for w, col in [(118, "253746"), (90, "364957"), (67, "405261")]:
        p.trace(arco(970, 535, 339, 175, count=145), col, w, a, close=True)
    for j in range(2):
        y = 359 + j * 352
        c1 = (ORANGE, BLUE)[j]
        x0, x1 = 628, 1312
        coil = indutor(x0, y, x1 - x0, n=8, lado=(-1) ** j)
        path = np.vstack(([[183, y]], coil, [[1750, y]]))
        p.trace(path, NAVY, 17, a)
        p.trace(path, c1, 9, a)
        rev = j == 1 and not cm
        p.fluxo(path, f.t, c1, a, 4.9, 105, 239, reverse=rev)
        for x_ in (381, 1555):
            p.arrow(x_, y, pi if rev else 0, WHITE, a, 15)
        f.tx(("A", "B")[j], 120, y + 13, 40, c1, a, 800)
    for j in range(2):
        # O comprimento e o sentido das setas representam as contribuições de fluxo.
        y = 499 + j * 70
        col = (ORANGE, BLUE)[j]
        r = clamp(1.3 * f.q + 0.16)
        rev = j == 1 and not cm
        x0, x1 = (1127, 812) if rev else (812, 1127)
        p.arrowline(x0, y, mix(x0, x1, r), y, col, a, 6, 15)
    f.tx(
        "Fluxos se somam|Fluxes add" if cm else "Fluxos se cancelam|Fluxes cancel",
        970,
        865,
        47,
        c,
        f.b,
        800,
        "c",
        1300,
    )


def cap4(f):
    k, g, _q, a, t, u = f.k, f.g, f.q, f.a, f.t, f.u
    if k == "ac":
        f.cam("J1", 81, 31, 52, 0.638, 0.457, turn=-33, zoom=0.744, tilt=13, z=6)
        g.glow("J1", ORANGE, 0.21, 0.57)
        p = f.paint("Especificação do UDR|UDR specification")
        f.keyline(
            "J1   /   Rede elétrica|J1   /   Mains",
            "100–240 V",
            "50 / 60 Hz     AC",
            ORANGE,
            97,
            319,
            685,
        )
        x = np.linspace(97, 686, 301)
        y = 682 - 88 * np.sin((x - 97) * 0.0264 - 2.71 * t)
        p.line(97, 682, 686, 682, GRAY, 2, 0.53 * a)
        p.trace(np.column_stack([x, y]), ORANGE, 5, a)
    elif k == "fusivel":
        f.cam("XF1", 36, 15, 68, 0.675, 0.453, turn=-25, zoom=0.824, tilt=19, z=7)
        f.shine("XF1", ORANGE, 0.51, 0.424)
        p = f.paint("Modelo 3D + M10|3D model + M10")
        p.dark("l", 0.96, 0.482)
        p.c.save()
        from arte import RECT

        p.c.clipRect(RECT(88, 195, 673, 456))
        girada(p, "M10", 13, 79, 829, 686, 0.51, 0.5, 1, 127, a)
        p.c.restore()
        p.ret(88, 195, 673, 456, ORANGE, 0.61 * a, 0, 2)
        f.chip("M10", 108, 259, WHITE, a, 25)
        f.tx("T2A   /   250 V", 90, 773, 62, WHITE, f.b, 800)
        f.label("XF1", "XF1", 1747, 336, ORANGE, "Fusível|Fuse", z=8.1)
    elif k == "retardo":
        p = f.empty("Corrente ilustrativa|Illustrative current")
        f.title("Por que o atraso?|Why the time delay?", y=213, sz=74)
        f.index(
            "Fusível   /   XF1|Fuse   /   XF1",
            "T  2 A",
            105,
            436,
            ORANGE,
            a,
            103,
            526,
            "Temporizado|Time delay",
        )
        curve = Grafico(f, (818, 362, 919, 372), (0, 10), (-0.06, 1.1))
        curve.grid([], [], "Corrente de entrada|Input current", "Tempo|Time", c=ORANGE)
        x = np.linspace(0, 10, 800)
        y = np.maximum(0, np.sin(2.88 * x)) ** 4 * (0.82 * np.exp(-x / 1.64) + 0.24)
        curve.plot(x, y, ORANGE, 10 * ease(u / 1.15))
        f.tx("Recarga inicial|Initial charge", 951, 437, 31, GOLD, f.b)
        p.arrowline(947, 440, 892, 452, GOLD, f.b)
    elif k == "mov":
        f.cam(
            "MOV1",
            49,
            164,
            43,
            0.672,
            0.456,
            turn=34,
            zoom=0.745,
            tilt=4,
            focus=0.184,
            z=7.8,
        )
        f.shine("MOV1", GOLD, 0.43, 0.41)
        p = f.paint("Leitura parcial|Partial marking")
        f.keyline("MOV1", "Varistor?", "TVR10511…", GOLD, 86, 284, 526)
        f.label(
            "MOV1",
            "MOV1",
            1752,
            703,
            GOLD,
            "Entre as linhas|Across the lines",
            z=9,
            a=f.b,
        )
    elif k == "surto":
        g.only("MOV1")
        f.cam(
            "MOV1",
            41,
            174,
            18,
            0.225,
            0.467,
            turn=38,
            zoom=0.82,
            tilt=4,
            focus=0.14,
            z=6.3,
        )
        g.glow("MOV1", GOLD, 0.42 + 0.52 * np.exp(-(((u - 0.44) / 0.113) ** 2)))
        p = f.paint("Resposta ilustrativa|Illustrative response")
        f.title("Surto de tensão|Voltage surge", x=742, y=238, sz=65, w=1022)
        x = np.linspace(0, 1, 571)
        y = (
            0.18
            + 0.13 * np.sin(8.47 * x - 0.6)
            + 0.81 * np.exp(-(((x - 0.415) / 0.046) ** 2))
        )
        z = np.minimum(y, 0.56) + np.maximum(y - 0.56, 0) * 0.082
        b = Grafico(f, (746, 339, 1006, 394), (0, 1), (0, 1.12))
        b.grid([], [], "", "Tempo|Time")
        b.plot(x, y, RED, ease(u / 0.74), w=3.1, dash=[9, 7], head=False)
        b.plot(x, z, GOLD, ease((u - 0.29) / 0.54), w=5.3)
        f.tx("Sem limitação|Unclamped", 1339, 394, 32, RED, min(a, ease(u * 4)), 700)
        f.tx("Com varistor|With varistor", 1329, 533, 32, GOLD, f.b)
    elif k == "choke":
        f.cam("XL1", 61, -19, 52, 0.656, 0.457, turn=60, zoom=0.793, tilt=-12, z=11)
        f.shine("XL1", GOLD, 0.34, 0.413)
        p = f.paint(MODEL)
        f.keyline(
            "XL1   /   Entrada|XL1   /   Input",
            "Duas bobinas|Two windings",
            "Um único núcleo|A single core",
            GOLD,
            83,
            311,
            618,
        )
    elif k in ("normal", "comum"):
        comum(f)
    elif k == "impede":
        g.only("XL1")
        f.cam("XL1", 58, 74, 47, 0.683, 0.45, turn=98, zoom=0.836, tilt=-23, z=9)
        p = f.paint("Função provável|Likely function")
        f.keyline(
            "XL1   /   EMI",
            "Filtro de\nmodo comum|Common-mode\nchoke",
            "Maior impedância ao ruído|Higher impedance to noise",
            AQUA,
            85,
            256,
            709,
        )
        f.chip("Z = V / I", 94, 730, ICE, f.b, 33)
    elif k == "diferenca":
        f.cam((22, -15, 10), 79, 7, 62, 0.548, 0.47, turn=23, zoom=0.867, tilt=10)
        f.shine("C23 XC5", GOLD, 0.46, 0.451)
        p = f.paint("Modelo 3D|3D model")
        f.label("XC5", "XC5", 138, 329, GOLD, "100 nF", z=12)
        f.label("C23", "C23", 1743, 516, GOLD, "330 nF", z=16)
        f.foot(
            "Modo diferencial|Differential mode",
            "Ruído entre as linhas|Noise between the lines",
        )
    elif k == "mpx":
        macrofoto(
            f,
            [
                (
                    "M11",
                    (0.55, 0.431, 1.028),
                    0,
                    "0,33 µF   =   330 nF|0.33 µF   =   330 nF",
                    "C23   /   MPX2",
                    GOLD,
                ),
                (
                    "M12",
                    (0.408, 0.623, 1.156),
                    10,
                    "0,1 µF   =   100 nF|0.1 µF   =   100 nF",
                    "XC5   /   X2",
                    AQUA,
                ),
            ],
            "Os dois capacitores X2|The two X2 capacitors",
        )
    elif k == "x2":
        p = f.empty("Filtro proposto|Proposed filter")
        f.title("Dois caminhos para o ruído|Two paths for noise", y=199, sz=66)
        for j, y in enumerate((384, 728)):
            p.line(181, y, 756, y, WHITE, 4, a)
            p.line(1166, y, 1740, y, WHITE, 4, a)
            p.trace(indutor(756, y, 410, n=6, lado=(1, -1)[j]), ORANGE, 4.5, a)
        for y in (534, 561):
            p.line(748, y, 1176, y, GRAY, 7, a)
        for x, name, num, c in [
            (497, "C23", "330 nF", GOLD),
            (1437, "XC5", "100 nF", AQUA),
        ]:
            p.dot(x, 384, 8, WHITE, a)
            p.dot(x, 728, 8, WHITE, a)
            capacitancia(p, x, 556, 344, c, a, 61)
            for sx, sy in [(384, 545), (567, 728)]:
                p.fluxo(
                    [(x, sx), (x, sy)],
                    f.t,
                    c,
                    a,
                    3.5,
                    58,
                    178,
                    reverse=sin(t * 2.61) < 0,
                )
            p.txt(name, x + 99, 549, 36, c, a, 800)
            p.txt(num, x + 99, 598, 31, WHITE, a, 700)
        p.txt("XL1", 961, 293, 37, ORANGE, a, 800, "c")
        f.tx(
            "Maior frequência, menor reatância capacitiva|Higher frequency, lower capacitive reactance",
            963,
            858,
            38,
            ICE,
            f.b,
            700,
            "c",
            1414,
        )
    else:
        assert k == "descarga"
        f.cam(
            (32.0, -24, -1.76), 33, -24, -72, 0.65, 0.47, turn=19, zoom=0.84, tilt=-12
        )
        f.shine("R72 R73", ORANGE, 0.46, 0.48)
        p = f.paint(HYP)
        rotas(f, "DESC", ORANGE, ease(u / 0.4), a)
        f.keyline("R72 + R73", "2 MΩ", "1 MΩ  +  1 MΩ", ORANGE, 107, 260, 562)
        f.chip("Somente na entrada|Input filter only", 94, 693, GOLD, f.b, 27, 502)
        f.label("R72", "R72", 1746, 298, ORANGE)
        f.label("R73", "R73", 1746, 706, ORANGE)
