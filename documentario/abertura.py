"""Abertura, fotos registradas, câmera e varredura tridimensional."""

from math import cos, pi, sin

import numpy as np
from cinema import (
    AQUA,
    BLUE,
    CONCEPT,
    GOLD,
    GRAY,
    HYP,
    ICE,
    MODEL,
    NAVY,
    OBS,
    ORANGE,
    RED,
    T1,
    VIOLET,
    WHITE,
    clamp,
    colorstrip,
    ease,
    mix,
    ramp,
    smooth,
    travel,
)

# isort: split
from arte import RECT
from grafia import rear, rotas


def aparelho(f, back=False):
    g = f.g
    # O enquadramento se refere à altura média da carcaça, não ao CAD interno.
    g.only("UDR")
    g.move("UDR", size=0.49)
    g.glow("UDR/aro", "118aff", 3.7)
    if back:
        f.cam((0, 23, 42), 111, 161, 8, 0.64, 0.46, turn=28, zoom=0.72, tilt=-2, roll=4)
        for i in (0, 1):
            g.glow("UDR/rj" + str(i + 2), AQUA, 0.72)
    else:
        f.cam(
            (0, 0, 45),
            212,
            -4,
            16,
            0.722,
            0.471,
            turn=-43,
            zoom=0.906,
            tilt=-8,
            focus=0.016,
        )
    p = f.paint("Ilustração 3D|3D illustration")
    if not back:
        for a in np.linspace(-1.12, 1.12, 15):
            x, y = g.proj([25.4 * sin(a), -25.4 * cos(a), 86.02])
            p.halo(x, y, 52, BLUE, 0.16)
        return
    for i in (0, 1):
        pt = (0, 28.6, (79 - 17 * i) * 0.49)
        f.label(
            pt,
            "PoE",
            1747,
            522 + 206 * i,
            AQUA,
            a=min(f.a, ease((f.dt - 0.44 * i) / 0.43)),
        )


def camera_ir(f, mode=False):
    g = f.g
    g.only("CAM CABO")
    u = ramp(0.263, 0.54, f.u) if not mode else ramp(0.12, 0.41, f.u)
    f.cam(
        (0, -6, 0),
        227,
        23,
        13,
        0.687,
        0.46,
        turn=-32,
        zoom=0.864,
        lens=64,
        tilt=-4,
        focus=0.014,
    )
    g.lum = 1.20 - 0.47 * u
    g.backbright = 1 - 0.49 * u
    g.glow("CAM/ir", "ff3830", 3.9 * u)
    p = f.paint("Exemplo de carga|Load example")
    for theta in np.arange(10) * pi / 5:
        x, y = g.proj((20 * cos(theta), -41.4, 20 * sin(theta)))
        p.halo(x, y, 71, "ff4d39", 0.43 * u)
        p.halo(x, y, 27, "ff796f", 0.74 * u)
        p.dot(x, y, 6, "fff0da", u)
    x, y = g.proj([0, -45.0, 0])
    p.halo(x, y, 66, ICE, 0.073)
    if mode:
        f.keyline(
            "Teste virtual|Virtual test",
            "A luz acende|Lights on",
            "A demanda aumenta|Demand rises",
            VIOLET,
            78,
            315,
            656,
        )
    else:
        f.keyline(
            "Câmera de rede|Network camera",
            "Visão noturna|Night vision",
            "Iluminadores infravermelhos|Infrared illuminators",
            RED,
            83,
            268,
            729,
        )
    xx = np.linspace(106, 680, 216)
    yy = 742 - 103 * ramp_array(np.linspace(0, 1, 216), 0.40, 0.42)
    p.line(105, 773, 680, 773, WHITE, 1.6, f.a * 0.45)
    t = clamp(f.u * 1.29)
    j = max(2, round(t * len(xx)))
    p.trace(np.column_stack([xx[:j], yy[:j]]), RED, 5, f.a)
    p.spark(xx[j - 1], yy[j - 1], RED, f.a, 6)
    f.tx("CONSUMO|POWER DRAW", 105, 588, 24, GRAY, f.a, "mono")


def ramp_array(x, a, b):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def exploded(f, t, span=212, x=0.52):
    g = f.g
    f.cam(
        (0, 1, 5),
        span,
        -17,
        33,
        x,
        0.462,
        turn=41,
        tilt=10,
        zoom=0.948,
        lens=69,
        focus=0.018,
        roll=-3,
    )
    g.opened(t)
    g.move("PCI/seda_F", (0, 0, 1.53 * t))
    g.move("PCI/seda_B", (0, 0, -1.53 * t))
    g.move("Terminais", (0, 0, -6.8 * t))
    g.scan = 1.56 * f.u - 0.25
    return f.paint(MODEL)


def cap1(f):
    g = f.g
    k = f.k
    a, q, t, u = f.a, f.q, f.t, f.u
    if k == "dois":
        f.header = False
        if f.dt < 2.42:
            # Texto original no FR4. A rotação de 180° põe as duas inscrições em pé.
            p = f.empty(OBS)
            z = mix(2.0, 2.87, travel(f.dt / 2.42))
            x0, y0 = 0.598, 0.302
            p.c.save()
            p.c.translate(1920, 1080)
            p.c.rotate(180)
            p.photo(5, 0, 0, 1920, 1080, x0, y0, z)
            p.c.restore()
            p.ret(0, 0, 1920, 1080, NAVY, 0.15)
            for i, (x, y, c) in enumerate(((0.492, 0.26, AQUA), (0.707, 0.345, BLUE))):
                amount = smooth((f.dt - 0.25 - i * 0.54) / 0.32)
                p.focusring(
                    960 - (x - x0) * 1920 * z,
                    540 - (y - y0) * 2560 * z,
                    132 * z / 2.65,
                    c,
                    amount,
                    t,
                )
            p.grad(0, 0, 1920, 254, [(0, NAVY, 0.94), (1, NAVY, 0)], True)
            f.chip("UNIFI DREAM ROUTER   /   UDR", 82, 106, WHITE, a, 26)
        else:
            z = travel((f.dt - 2.4) / (f.dur - 2.4))
            g.cam(
                (31.1, 29.7, 7.15),
                49.5 - 10 * z,
                42 - 25 * z,
                61 + 10 * z,
                0.49,
                0.481,
                -7 + 7 * z,
                70,
                0.19,
            )
            f.shine("J3", AQUA, 0.55, 0.35)
            f.shine("XJ2", BLUE, 0.72, None)
            p = f.paint()
            for i, (ref, num, x, y, c) in enumerate(
                [("J3", "22 V", 110, 309, AQUA), ("XJ2", "54 V", 1810, 723, BLUE)]
            ):
                aa = min(a, ease((f.dt - 2.43 - i * 1.58) / 0.355))
                p.dark("l" if i == 0 else "r", 0.84, 0.32)
                tx = 110 if i == 0 else 1810
                align = "l" if i == 0 else "r"
                p.txt(ref, tx, y - 106, 31, c, aa, "mono", align)
                p.txt(num, tx, y + 31, 113, WHITE, aa, 800, align, 397, shadow=True)
                left = tx + (-347 if i else 0)
                endp = left if i else left + 347
                p.line(left, y + 68, left + 347, y + 68, c, 3.6, aa)
                x1, y1 = g.point(ref)
                p.line(endp, y + 68, x1, y1, c, 2.3, aa)
                p.spark(x1, y1, c, aa, 7)
    elif k == "quatro":
        f.header = False
        r = ramp(0.016, 0.46, u)
        g.only(
            "T1/carretel T1/N1 T1/N2 T1/ferrite_superior T1/ferrite_inferior T1/faixa T1/isolamento"
        )
        g.bobinas()
        for group, d in [
            ("faixa", 52),
            ("ferrite_superior", 39),
            ("ferrite_inferior", -38),
            ("isolamento", 35),
        ]:
            g.move("T1/" + group, (0, 0, r * d))
        g.cam(
            T1,
            64 - 25 * r,
            -35 + 107 * q,
            48 - 36 * r,
            0.5 + 0.154 * r,
            0.468,
            6 - 9 * q,
            67,
            0.16,
        )
        progress = ramp(0.355, 0.895, u)
        g.grow("T1/N2", 0.94 * progress + 0.0001)
        g.glow("T1/N2", AQUA, 0.94, 1 - 0.58 * r)
        p = f.paint()
        f.keyline(
            "Secundário|Secondary",
            "4 espiras|4 turns",
            "Uma única bobina|One winding",
            AQUA,
            103,
            333,
            665,
            True,
            a * r,
        )
        f.chip(
            "T1   /   Semitel   •   Modelo|T1   /   Semitel   •   Model",
            84,
            746,
            GOLD,
            a * r,
            24,
            581,
        )
        colorstrip(p, 101, 620, 476, a * r, AQUA, progress)
        for i in range(4):
            p.line(
                101 + i * 124,
                605,
                205 + i * 124,
                605,
                AQUA,
                8,
                (0.14 + 0.84 * clamp(progress * 4 - i)) * a * r,
            )
    elif k == "enigma":
        f.header = False
        f.cam((2, 1, 7), 159, -21, 49, 0.63, 0.46, turn=27, zoom=0.962, focus=0.047)
        g.glow("T1", GOLD, 0.54, 0.37)
        f.shine("J3 XC4 XC3", AQUA, 0.56, None)
        f.shine("XJ2 PC5 PC64", BLUE, 0.67, None)
        p = f.paint(HYP)
        p.dark("l", 0.99, 0.493)
        p.cap(f.tr("UM SECUNDÁRIO|ONE SECONDARY"), 97, 265, 700, GOLD, a, 30)
        p.txt("22 V", 91, 453, 147, AQUA, a, 800)
        p.txt("54 V", 91, 631, 147, BLUE, min(a, ease((f.dt - 1.08) / 0.4)), 800)
        p.txt("?", 501, 631, 151, WHITE, f.b, 800)
        f.tx("Como?|How?", 102, 753, 57, WHITE, f.b, 700)
        if f.b > 0:
            for ref, c in (("J3", AQUA), ("XJ2", BLUE)):
                x, y = g.point(ref)
                p.focusring(x, y, 57, c, f.b, t)
    elif k == "nome":
        f.header = False
        if f.dt < 3.61:
            aparelho(f)
            p = f.tela
            p.cap(
                f.tr("POR DENTRO DA FONTE|INSIDE THE POWER SUPPLY"),
                99,
                236,
                845,
                ICE,
                a,
                31,
            )
            p.txt("UniFi", 93, 409, 107, WHITE, a, 800)
            p.txt("Dream", 88, 564, 150, WHITE, a, 800)
            p.txt("Router", 88, 718, 150, WHITE, a, 800)
            p.line(100, 794, 100 + 663 * ease(f.dt / 1.8), 794, AQUA, 5, a)
        else:
            f.photo(
                ("56", 2.95 + (f.dt - 3.61)),
                (0.513, 0.507),
                1.13,
                0.08,
                (0.03, -0.01),
                0.063,
            )
            f.foot("Placa original|Original board", "11-03259-07", AQUA)
    elif k == "rede":
        aparelho(f, True)
        f.keyline(
            "UniFi Dream Router",
            "2 portas|2 ports",
            "Power over Ethernet",
            AQUA,
            107,
            296,
            593,
            False,
        )
        f.chip("PoE   /   44–57 V", 92, 678, AQUA, f.b, 34)
    elif k == "camera":
        camera_ir(f)
    elif k == "gancho":
        p = f.empty("Teste de carga|Load test")
        f.title("Qual tensão cai?|Which voltage dips?", y=263, sz=87)
        for i, c in enumerate((AQUA, BLUE)):
            yy = 458 + 218 * i
            p.txt(("22 V", "54 V")[i], 103, yy + 30, 73, c, a, 800)
            xx = np.linspace(413, 1465, 340)
            v = yy + 2.7 * np.sin(xx * 0.147 + i) + 1.91 * np.sin(xx * 0.343 + 12 * u)
            p.trace(np.column_stack([xx, v]), c, 4, a, ease(u / 0.53))
            p.spark(mix(413, 1465, ease(u / 0.53)), yy, c, a, 5)
            p.line(1465, yy, 1660, yy, WHITE, 2, a * 0.54, dash=[10, 13])
            p.txt("?", 1715, yy + 30, 81, WHITE, min(a, ease((u - 0.33) / 0.22)), 800)
        p.line(1485, 372, 1485, 768, GOLD, 2.3, a, dash=[8, 10])
        f.tx("Aumento de carga|Load increase", 1485, 333, 32, GOLD, a, 700, "c", 516)
        f.chip(
            "22 V    /    54 V    /    Ambas?|22 V    /    54 V    /    Both?",
            92,
            833,
            WHITE,
            f.b,
            30,
            1174,
        )
    elif k == "explodir":
        exploded(f, ramp(0.03, 0.426, u) * (1 - ramp(0.57, 0.98, u)), 214)
        f.foot(
            "Reconstrução em 3D|3D reconstruction",
            "Da tomada à saída|From the outlet to the load",
        )
    elif k == "aviso":
        f.cam((-4.7, -10, 13), 88, 34, 43, 0.706, 0.455, turn=-19, tilt=4, zoom=0.76)
        f.shine("XC1 XC2", ORANGE, 0.52, 0.21)
        p = f.paint("Segurança elétrica|Electrical safety")
        f.keyline(
            "Alta tensão|High voltage",
            "Perigo|Danger",
            "Os capacitores podem reter carga\nmesmo com o cabo desconectado.|Capacitors can hold a charge\neven after unplugging.",
            ORANGE,
            109,
            322,
            786,
            True,
        )
        f.label(
            "XC1", "400 V", 1760, 746, ORANGE, "Tensão nominal|Rated voltage", a=f.b
        )
    else:
        assert k == "seguro"
        p = f.photo(1, (0.516, 0.5), 1.15, 0.098, (-0.028, 0.04), 0.48)
        p.dark("l", 0.98, 0.704)
        f.keyline(
            "Estudo virtual|Virtual study",
            "Não energize|Keep power off",
            "Não toque nos terminais.|Keep clear of the terminals.",
            ORANGE,
            95,
            314,
            976,
            False,
        )
        f.chip(
            "Fotos   +   modelos   +   simulações|Photos   +   models   +   simulations",
            94,
            694,
            WHITE,
            f.b,
            29,
            989,
        )
        x, y = 1536, 482
        p.trace(
            [(x, y - 163), (x - 181, y + 141), (x + 181, y + 141)],
            NAVY,
            a=0.86 * a,
            close=True,
            fill=True,
        )
        p.trace(
            [(x, y - 163), (x - 181, y + 141), (x + 181, y + 141)],
            GOLD,
            9,
            a,
            close=True,
        )
        p.trace(
            [
                (x + 15, y - 82),
                (x - 57, y + 31),
                (x - 4, y + 24),
                (x - 22, y + 106),
                (x + 60, y - 13),
                (x + 9, y - 8),
            ],
            GOLD,
            a=a,
            fill=True,
        )


def cap2(f):
    k, g = f.k, f.g
    q, u, a, t = f.q, f.u, f.a, f.t
    if k == "filme":
        p = f.photo(
            ("54", 3.15 + f.dt), (0.503, 0.516), 1.16, 0.046, (0.016, -0.016), 0.044
        )
        f.foot(
            "Filmagem 9554|Footage 9554", "A borda do capacitor|Watch the capacitor rim"
        )
    elif k == "paralaxe":
        p = f.empty(CONCEPT)
        f.title("Paralaxe|Parallax", y=220, sz=78)
        # Centro de projeção móvel e raios que passam pelo mesmo objeto.
        x = 575 + 798 * q
        y = 291
        p.line(150, 816, 1770, 816, AQUA, 7, a)
        for h, col, px in ((228, BLUE, 1105), (99, ORANGE, 725)):
            py = 816 - h
            pos = px + (px - x) * h / (py - y)
            p.ret(px - 51, py, 102, h, col, 0.21 * a, 6)
            p.ret(px - 51, py, 102, h, col, 0.76 * a, 6, 2)
            p.line(x, y, px, py, col, 2.5, a)
            p.line(px, py, pos, 816, col, 2.3, a * 0.7, dash=[10, 8])
            p.spark(px, py, col, a)
            p.spark(pos, 816, col, a, 7.5)
            origin = px + (px - 575) * h / (py - y)
            p.line(origin, 835, pos, 835, col, 6.5, a)
        p.line(575, 257, 1373, 257, GRAY, 2, a * 0.63, dash=[5, 8])
        p.ret(x - 38, y - 66, 76, 48, WHITE, a, 7)
        p.trace(
            [(x - 14, y - 20), (x - 22, y + 2), (x + 22, y + 2), (x + 14, y - 20)],
            WHITE,
            2,
            a,
            fill=True,
        )
        f.tx("Placa|Board", 1660, 785, 30, AQUA, a)
        f.tx("Mais alta|Taller", 1212, 615, 32, BLUE, a)
        f.tx("Mais baixa|Shorter", 422, 740, 32, ORANGE, a)
    elif k == "poses":
        p = f.empty("Registro óptico|Optical alignment")
        f.index("Vistas alinhadas|Aligned views", "67", 100, 279, ICE, a, 139, 480)
        f.barlist(
            [
                ("Fotos|Photos", "8", WHITE),
                ("Quadros|Frames", "59", WHITE),
                ("Furos|Holes", "4", ICE),
            ],
            w=436,
            y=579,
        )
        for j, (im, x, y, r) in enumerate(
            [(1, 820, 211, -9), (3, 945, 284, 8), (14, 1047, 362, -4)]
        ):
            aa = ease((f.dt - 0.42 * j) / 0.76)
            p.c.save()
            p.c.translate(x + 377 + (1 - aa) * 444, y + 232)
            p.c.rotate(r * (1 - q * 0.61))
            f.screen(im, -377, -232, 754, 464, (0.47, 0.49, 1.02), "", "fcfcff", aa)
            p.c.restore()
        if f.b > 0:
            f.chip("SIFT   /   COLMAP", 1189, 822, ICE, f.b)
    elif k in ("nuvem", "buracos"):
        cloud = k == "nuvem"
        if cloud:
            g.nuvem = mix(-0.4, 1.34, ramp(0, 0.74, u))
            f.cam(
                (0, 0, 4),
                193,
                -22,
                49,
                0.668,
                0.47,
                turn=61,
                zoom=0.91,
                tilt=-24,
                focus=0,
            )
        else:
            g.nuvem = 1.1
            f.cam("XC1", 73, 24, 55, 0.633, 0.421, turn=45, zoom=0.67, tilt=27, focus=0)
        p = f.paint("Nuvem de pontos   /   R10|Point cloud   /   R10")
        if cloud:
            f.keyline(
                "Fotogrametria|Photogrammetry",
                "1.241.911|1,241,911",
                "pontos coloridos|colored points",
                ICE,
                97,
                294,
                590,
                True,
            )
            f.chip("86 pares estéreo|86 stereo pairs", 89, 652, ICE, f.b, 26, 460)
        else:
            f.keyline(
                "Superfície refletiva|Reflective surface",
                "Pontos\nausentes|Missing\npoints",
                "Falha de correspondência|Matching failed",
                GOLD,
                86,
                296,
                604,
            )
            x, y = g.point("XC1", 25.4)
            p.focusring(x, y, 184, ICE, a, t)
    elif k == "medida":
        g.only("PCI")
        f.cam(
            (0, 0, 0),
            220,
            -5,
            83,
            0.535,
            0.442,
            turn=8,
            zoom=0.933,
            tilt=10,
            focus=0,
            lens=98,
        )
        p = f.paint("Referência de escala|Scale assumption")
        gpts = g.proj([(-50, -42, 0), (50, -42, 0), (-56, -37.5, 0), (-56, 37.5, 0)])
        for j, (x1, x2, lab) in enumerate(
            [(gpts[0], gpts[1], "100 mm"), (gpts[2], gpts[3], "75 mm")]
        ):
            p.ruler(*x1, *x2, ICE, a)
            x, y = (x1 + x2) / 2
            f.chip(lab, x - (191 if j else 74), y + (0 if j else -12), WHITE, a)
        f.chip("Dimensões adotadas|Assumed dimensions", 95, 174, ICE)
    elif k == "altura":
        g.nuvem = 1.11
        f.cam(
            (33.55, -22.75, 7),
            47,
            80,
            17,
            0.667,
            0.472,
            turn=14,
            zoom=0.91,
            tilt=-12,
            focus=0,
        )
        p = f.paint("Estimativa óptica   /   R10|Optical estimate   /   R10")
        f.keyline(
            "C23   /   Altura|C23   /   Height",
            "14,3 mm|14.3 mm",
            "Topo em relação à placa|Height above the board",
            ICE,
            101,
            287,
            676,
        )
        f.chip("R09   /   16,75 mm|R09   /   16.75 mm", 89, 628, GOLD, f.b)
        x, y = g.proj((39, -12, 0))
        v, w = g.proj((39, -12, 14.3))
        p.ruler(x, y, v, w, ICE, a, 3.8)
    elif k == "verso":
        g.cam(
            (0, 0, 3),
            180 - 18 * q,
            15 - 35 * q,
            63 - 135 * q,
            0.52,
            0.461,
            -4 + 8 * q,
            85,
            0.017,
        )
        f.shine("Terminais", ICE, 0.73, 0.69)
        p = f.paint(MODEL)
        f.foot(
            "01   /   02",
            "Face dos componentes|Component side"
            if q < 0.475
            else "Face de solda|Solder side",
        )
    elif k == "registro":
        p, xy, scale = rear(
            f, "b07", 22.2, 22.4, 44.2, 0.5, 0.44, 0.963, (-0.57, 0.66), 0.18
        )
        f.source = "Fotos 07 + 08   /   Registro|Photos 07 + 08   /   Alignment"
        x = 1920 * (1 - ramp(0.13, 0.7, u))
        p.c.save()
        p.c.clipRect(RECT(x, 0, 1920, 1080))
        p.photo("b08", *xy((0, 75)), 100 * scale, 75 * scale)
        p.ret(0, 0, 1920, 1080, NAVY, 0.12)
        p.grad(0, 0, 1920, 164, [(0, NAVY, 0.83), (1, NAVY, 0)], True)
        p.c.restore()
        p.line(x, 0, x, 1080, ICE, 4, a)
        p.grad(x, 0, 83, 1080, [(0, ICE, 0.38), (1, ICE, 0)])
        for pos, c, r in [
            ((5.1, 16.65), GOLD, 3.28),
            ("T1.A", AQUA, 1.97),
            ("T1.B", BLUE, 1.97),
        ]:
            p.focusring(*xy(pos), r * scale, c, a, t)
        pts = [xy(q) for q in ("T1.B", (29.85, 21.7), (27.25, 24.3), (27.25, 26.03))]
        p.fluxo(pts, t, BLUE, f.b, 4, 86, 134, ease(f.word / 1.58))
        f.label(pts[-1], "D6", 1750, 312, ICE, "Cobre visível|Visible copper", a=f.b)
        f.chip("07   /   08", 96, 195, WHITE)
    elif k == "resina":
        p = f.empty("Filmagem + foto 21|Footage + photo 21")
        f.screen(
            ("wa", 9.04 + f.dt * 0.85), 810, 151, 977, 702, (0.501, 0.548, 1.06), "XG1"
        )
        f.keyline(
            "XQ1",
            "3 terminais|3 terminals",
            "Sob a resina|Under the resin",
            ICE,
            87,
            246,
            651,
            False,
        )
        f.screen(21, 95, 536, 581, 302, (0.49, 0.331, 1.24), "21", a=f.b)
    else:
        assert k == "chaveleg"
        f.cam((10, -12, -1.7), 71, 7, -74, 0.666, 0.448, turn=13, zoom=0.783, tilt=-7)
        f.shine("PCI Terminais", AQUA, 0.08, 0.52)
        p = f.paint("Leitura do esquema|Reading the schematic")
        rotas(f, "AC_X AC_Y BUS DRENO CLAMP HOT", AQUA, ease(u / 0.84), a, "B", True)
        p.dark("l", 0.96, 0.51)
        p.cap(f.tr("NÍVEIS DE EVIDÊNCIA|EVIDENCE"), 99, 263, 603, ICE, a, 28)
        for j, (text, c) in enumerate(
            (
                ("Cobre aparente|Visible copper", AQUA),
                ("Ligação proposta|Proposed path", GOLD),
                ("Simulação|Simulation", VIOLET),
            )
        ):
            v = 410 + 128 * j
            b = min(a, ease((f.dt - 0.24 - j * 0.97) / 0.5))
            if j < 2:
                p.line(102, v, 222, v, c, 5, b, dash=([14, 11] if j else None))
            else:
                x = np.linspace(102, 222, 120)
                p.trace(
                    np.column_stack([x, v - 18 * np.sin((x - 102) * 0.073 + t * 2)]),
                    c,
                    4,
                    b,
                )
            f.tx(text, 265, v + 14, 39, WHITE, b, 700, maxw=485)
