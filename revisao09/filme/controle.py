"""Capítulos 09–13. Malhas, elevador, ensaios e conclusão."""

from math import cos, pi, sin

import numpy as np
from arte import GRAY, NAVY, SOFT, WHITE, arco, bezier, ease, fadeup, formatar, ler, pg
from grafia import (
    RESULT,
    YLW,
    Grafico,
    badge,
    capacitancia,
    chave,
    circle,
    diodo,
    fio,
    indicador,
    indutor,
    lev,
    lista,
    medidor,
    rear,
    resistor,
    sob,
)
from motor import AQUA, BLUE, GOLD, ORANGE, PADS, PECAS, PINK, T1, clamp, smooth, xyz
from planos import CAPS, FPS


def emissor(f):
    n = f.num
    t = f.t
    p = f.empty("DIAGRAMA CONCEITUAL   /   U8")
    if n == 7:
        valor = 0.57 + 0.27 * sin(4 * t)
        ca = 1.0
        cb = sob(f, 1.84)
    else:
        valor = 0.1 + 0.84 * (f.i if n == 10 else 1.0 - f.i)
        ca = cb = f.b
    if n == 7:
        p.txt("Luz através da barreira", 98, 219, 69, WHITE, f.a, 800)
    else:
        p.txt("A tensão de saída sobe" if n == 10 else "A tensão de saída cai", 98, 219, 66, WHITE, f.a, 800)
    p.cap("SECUNDÁRIO", 193, 346, 560, AQUA, ca)
    p.cap("PRIMÁRIO", 1184, 346, 605, ORANGE, cb)
    p.ret(813, 298, 45, 472, AQUA, 0.038 * ca)
    p.line(835, 297, 835, 770, WHITE, 2, 0.56 * ca, dash=[7, 13])
    p.ret(184, 396, 1117, 358, WHITE, 0.19 * ca, 46, 2.6)
    p.txt("LED", 281, 590, 38, WHITE, ca, 700)
    p.txt("+", 298, 476, 34, AQUA, ca, 800)
    p.txt("−", 298, 704, 34, AQUA, ca, "bold")
    p.trace([(353, 465), (554, 465), (554, 694), (353, 694)], AQUA, 4, ca)
    diodo(p, 554, 578, pi * 0.5, 52, AQUA, ca)
    p.halo(554, 578, 90 + 112 * valor, AQUA, (0.19 + 0.62 * valor) * ca)
    p.dot(554, 578, 18 * valor, WHITE, ca * valor)
    p.line(1038, 503, 1038, 654, ORANGE, 7, cb)
    p.trace([(1038, 548), (1141, 481), (1141, 458), (1230, 458)], ORANGE, 5, cb)
    p.trace([(1038, 615), (1141, 672), (1141, 698), (1230, 698)], ORANGE, 5, cb)
    p.arrow(1113, 657, 0.517, ORANGE, cb, 15)
    p.halo(1047, 580, 127, ORANGE, valor * 0.68 * cb)
    for i in range(5):
        y = 502 + i * 38
        p.line(643, y, 995, y, AQUA, 2.0, ca * valor * 0.25)
        for j in range(3):
            u = (0.62 * t + i * 0.228 + j / 3.0) % 1.0
            x = 639 + 348 * u
            alpha = ca * fadeup(u) * (0.11 + 0.89 * valor)
            p.halo(x, y, 40, AQUA, 0.61 * alpha)
            p.line(x - 8, y, x + 7, y, AQUA, 5, alpha)
            p.arrow(x + 9, y, 0, WHITE, alpha, 6)
    if n == 7:
        p.txt("Emissor", 473, 829, 38, AQUA, ca, 700, "c")
        p.txt("Fototransistor", 1120, 829, 38, ORANGE, cb, 700, "c")
        p.txt("U8", 1404, 526, 99, WHITE, f.a, 800)
        p.txt("Acoplamento\nóptico", 1408, 610, 42, GRAY, f.a, 700)
    else:
        alt = 1.0 - valor
        p.txt("Mais luz" if n == 10 else "Menos luz", 474, 827, 36, AQUA, f.a, 700, "c")
        p.txt("Resposta do controle", 1436, 465, 29, GRAY, f.a, 700, maxw=357)
        sx = 1417
        sy = 658
        pts = []
        for j in range(4):
            x = sx + j * 91
            lift = 115
            borda = x + 22 + alt * 51
            pts.extend(
                [(x, sy), (x + 8, sy), (x + 8, sy - lift), (borda, sy - lift), (borda, sy), (x + 91, sy)]
            )
        p.trace(pts, ORANGE, 4, f.a)
        p.txt("Menos energia" if n == 10 else "Mais energia", 1418, 744, 39, ORANGE, f.e, 800, maxw=358)
        p.txt("por pulso", 1419, 798, 36, GRAY, f.e, 600)


def bloco(p, x, y, nome, sub, c, a, w=356, h=139):
    p.campo(x - w * 0.5, y - h * 0.5, w, h, a, c)
    p.txt(nome, x, y - 2, 40, WHITE, a, 800, "c", maxw=w - 42)
    p.txt(sub, x, y + 43, 27, c, a, 600, "c", maxw=w - 42)


def anel(f):
    p = f.empty("CONTROLE   /   PRINCÍPIO DE FUNCIONAMENTO")
    p.txt("Realimentação", 91, 225, 79, WHITE, f.a, 800)
    pts = [(353, 394), (946, 394), (1550, 394), (1550, 721), (946, 721), (353, 721), (353, 394)]
    p.fluxo(pts, f.t, AQUA, f.a, 4, 169, 278, ease(f.u * 1.62))
    for i, (x, y) in enumerate(pts[:-1]):
        h = [
            ("U4", "Comando da chave", ORANGE),
            ("T1", "Transferência", GOLD),
            ("22 V", "Saída isolada", AQUA),
            ("U7", "Referência provável", AQUA),
            ("U8", "Acoplamento óptico", BLUE),
            ("Correção", "Energia por pulso", ORANGE),
        ][i]
        bloco(p, x, y, *h, sob(f, 0.24 * i))
    for x, y, r in [
        (662, 394, 0),
        (1249, 394, 0),
        (1550, 557, pi * 0.5),
        (1249, 721, pi),
        (662, 721, pi),
        (353, 557, -pi * 0.5),
    ]:
        p.arrow(x, y, r, WHITE, sob(f, 1.56), 14)
    p.txt("Ganhos de controle aproximados", 948, 569, 33, GOLD, f.e, 700, "c")


def cap9(f):
    g = f.g
    n = f.num
    k = f.cena
    a = f.a
    if k == "aux":
        if n == 1:
            g.only("T1/N1 T1/N2 T1/N3 T1/N4")
            g.bobinas()
            g.cam(T1, 58 - 3 * f.i, 26 + 72 * f.i, 27 - 14 * f.i, 0.676, 0.51, -18, 67, 0.04)
            g.move("T1/N4", (0, 0, 8.1 * f.i))
            g.glow("T1/N4", PINK, 0.81, 0.25)
            p = f.paint()
            f.txt("Enrolamento N4", "3 espiras", "Alimentação auxiliar", PINK, 87, 267, 654, shade=False)
            f.chip("Pinos 2   e   1", 109, 592, PINK)
        elif n == 2:
            f.cam(
                (-35.0, -17.3, -1.84),
                67,
                12,
                -73,
                0.507,
                0.459,
                turn=-19,
                zoom=0.86,
                tilt=-10,
                focus=0.14,
                alone=True,
            )
            f.shine("D9 R1", PINK, 0.61, 0.42)
            p = f.paint("MODELO 3D   /   RAMO PROPOSTO")
            f.path(["T1.2", "D9.1", "D9.2", "R1.1"], PINK, p=ease(f.u * 1.87), z=-2.3, a=a)
            f.label("D9", "D9", 240, 700, PINK, "Diodo de recarga", a=sob(f, 0.84))
            f.label("XC6.1", "XC6", 1754, 235, GOLD, "Eletrolítico auxiliar")
            f.label("T1.2", "Pino 2", 1716, 547, PINK)
        else:
            p = f.empty("SIMULAÇÃO   /   127 V")
            f.txt("Auxiliar   /   Modelo", "16,5 V", "Média entre 6 e 8 ms", PINK, 117, 223, 590, shade=False)
            lista(
                f,
                [("Espiras N4", "3", PINK), ("Espiras N2", "4", AQUA), ("Relação", "0,75", WHITE)],
                x=103,
                y=580,
                w=486,
            )
            d = ler("degrau_nominal")
            tx = d["t"] * 1e3
            b = Grafico(p, 811, 311, 940, 380, (0.0, 8.0), (15.91, 16.67))
            b.eixo("tempo (ms)", "alimentação do controle (V)", range(9), [16.0, 16.2, 16.4, 16.6], a, 24, 1)
            b.shade(6, 8, PINK, 0.1 * a)
            b.hor(16.50, PINK, a)
            b.plot(tx, d["vcc"], PINK, 0.22 * a)
            ts = 8 * ease(f.u)
            b.plot(tx, d["vcc"], PINK, a, ts)
            b.dot(ts, np.interp(ts, tx, d["vcc"]), PINK, a)
    elif k == "isolamento":
        if n == 4:
            f.cam(
                (-27.0, -0.4, -1.82),
                136,
                7,
                -63,
                0.568,
                0.435,
                turn=-13,
                zoom=0.84,
                tilt=-18,
                focus=0.045,
                alone=True,
            )
            f.shine("U4", ORANGE, 0.84, 0.49)
            f.shine("U7 U8", AQUA, 0.62, None)
            p = f.paint()
            f.label("U4", "Controle", 216, 238, ORANGE, "Lado primário")
            f.label("T1.A", "22 V", 1716, 727, AQUA, "Lado secundário", a=f.e)
        else:
            p, xy, s = rear(f, "b07", 27.0, 37.4, 58, 0.497, 0.456, 0.88, pan=(1.2, 0.6), shade=0.24)
            y = xy((0, 38.1))[1]
            xx = xy((42.5, 39.4))[0]
            p.grad(0, 0, 1920, y, [(0, ORANGE, 0.22), (1, ORANGE, 0.03)], True)
            p.grad(0, y, 1920, 1080 - y, [(0, AQUA, 0.02), (1, AQUA, 0.18)], True)
            p.ret(0, y - 2.72 * s, xx, 5.44 * s, NAVY, 0.48 * a)
            for m in [-1, 1]:
                p.line(0, y + 2.72 * s * m, xx, y + 2.72 * s * m, GOLD, 3, a, ease(f.u * 1.5), [9, 13])
            badge(p, "Primário", 708, 272, ORANGE, a, 36)
            badge(p, "Secundário", 708, 760, AQUA, a, 36)
            badge(p, "Separação aparente", 708, y + 7, WHITE, a, 33)
    elif k == "opto":
        if n == 6:
            f.cam("U8", 25, 12, -48, 0.688, 0.455, turn=-31, zoom=0.68, tilt=-14, focus=0.56, alone=True)
            f.shine("U8", AQUA, 0.23, 0.4)
            p = f.paint("MODELO 3D   +   MICROGRAFIA M02")
            f.screen("M02", 90, 170, 602, 572, (0.51, 0.49, 1.05 + 0.23 * f.i), "M02   /   1008")
            f.label("U8", "U8", 1710, 716, AQUA, "Optoacoplador")
        else:
            emissor(f)
    elif k == "ref":
        if n == 8:
            f.cam("U7", 18, 6, -54, 0.646, 0.412, turn=23, tilt=-10, focus=0.46, alone=True)
            f.shine("U7", GOLD, 0.33, 0.43)
            p = f.paint("MODELO 3D   +   MICROGRAFIA M06")
            f.screen("M06", 97, 183, 564, 587, (0.254, 0.532, 1.34 + 0.19 * f.i), "M06   /   T4A3", GOLD)
            f.label("U7", "U7", 1773, 712, GOLD, "Possível TL432A")
        else:
            f.cam(
                (-42.3, 7.6, -2.7),
                25,
                -11,
                -64,
                0.667,
                0.454,
                turn=16,
                zoom=0.79,
                tilt=-11,
                focus=0.22,
                alone=True,
            )
            f.shine("R41 R42", GOLD, 0.59, 0.35)
            f.shine("U7 R46 U8", AQUA, 0.25, None)
            p = f.paint("MODELO 3D   /   FUNÇÕES PROPOSTAS")
            f.txt("Amostra da saída", "Divisor", "R41   +   R42", GOLD, 85, 210, 499)
            p.line(270, 503, 270, 555, WHITE, 4, a)
            p.trace(resistor(270, 555, 96), GOLD, 4, a)
            p.trace([(270, 651), (270, 698), *resistor(270, 698, 96), (270, 835)], GOLD, 4, a)
            p.line(270, 672, 509, 672, AQUA, 4, a)
            p.arrow(509, 672, 0, AQUA, f.e, 12)
            p.dot(270, 672, 8, WHITE, a)
            p.txt("22 V", 146, 519, 28, WHITE, a, 700)
            p.txt("R42", 147, 612, 28, GRAY, a, "mono")
            p.txt("R41", 147, 758, 28, GRAY, a, "mono")
            p.txt("U7", 539, 683, 34, AQUA, f.e, 700)
            p.txt("SEC", 147, 837, 25, GRAY, a, "mono")
            f.label("U7", "U7", 1766, 638, AQUA, a=f.e)
    elif k == "luz":
        emissor(f)
    elif k == "malha":
        anel(f)
    else:
        raise KeyError(f.ref)


def caminho_22(f):
    g = f.g
    n = f.num
    g.cam((4.0, 25, 6.95), 127 - 15 * f.q, -8 + 11 * f.q, 66 + 13 * f.q, 0.522, 0.468, 0, 70, 0.06)
    f.shine("J3 XC3 XC4", AQUA, 0.42, 0.34)
    if n == 2:
        f.shine("XJ2 PC64 PC5 XL2", BLUE, 0.47, None)
    f.paint("FLUXO FUNCIONAL   /   MODELO 3D")
    f.path(
        ["XC4", (-27.0, 32.0, 12.8), (-20, 35.1, 11.0), (18.0, 35.1, 9.0), "J3"],
        AQUA,
        w=4.9,
        space=113,
        p=ease(f.gtime / 3.43),
        a=f.b * (1.0 if n == 1 else 0.49),
        dash=[13, 9],
    )
    if n == 1:
        f.label("J3", "22 V", 1646, 224, AQUA, "J3   /   Após o filtro", a=sob(f, 1.26))
        f.tag("01   /   Saída direta", "Caminho de 22 V", AQUA)
    else:
        f.path(
            [
                "XC4",
                (-15.9, 27.0, 10.2),
                (-9.56, 22.0, 8.0),
                "XL2",
                (13.45, 22.0, 4.1),
                "PC64",
                (27.0, 24.0, 9.0),
                "XJ2",
            ],
            BLUE,
            w=5.1,
            space=114,
            p=ease(f.dt / 3.5),
            a=f.a,
            dash=[13, 10],
        )
        f.label("XJ2", "54 V", 1783, 696, BLUE, "XJ2   /   Após elevação", a=f.e)
        f.tag("02   /   Segunda etapa", "Elevador síncrono", BLUE)


def poe(f):
    p = f.empty("DIAGRAMA   /   POWER OVER ETHERNET")
    t = f.t
    p.cap("ALIMENTAÇÃO PELO CABO DE REDE", 95, 188, 1084, BLUE, f.a)
    p.txt("PoE", 84, 377, 162, WHITE, f.a, 800)
    p.txt("Energia e dados", 476, 370, 57, GRAY, f.a, 600)
    aa = f.a
    # Pares trançados em corte esquemático. Os canais não representam pinagem.
    p.ret(81, 461, 1758, 336, SOFT, 0.08 * aa, 106)
    p.ret(81, 461, 1758, 336, SOFT, 0.25 * aa, 106, 2)
    for i, c in enumerate([ORANGE, AQUA, BLUE, "ddad87"]):
        yy = 526 + 69 * i
        x = np.linspace(133, 1783, 389)
        theta = x * (0.032 + 0.0038 * i) + i + t * 0.24
        for j in [1, -1]:
            u = yy + 17 * np.sin(theta) * j
            cor = c if j > 0 else pg(c, WHITE, 0.74)
            p.trace(list(zip(x, u)), NAVY, 18, 0.82 * aa)
            p.trace(list(zip(x, u)), cor, 12, aa * 0.94)
            p.trace(list(zip(x, u - 3)), WHITE, 2.1, aa * 0.57)
        # Trechos da hélice que ficam acima do outro condutor.
        indices = np.where(np.cos(theta) > 0)[0]
        for segment in np.split(indices, np.where(np.diff(indices) > 1)[0] + 1):
            pt = np.column_stack([x[segment], yy + 17 * np.sin(theta[segment])])
            p.trace(pt, NAVY, 18, aa)
            p.trace(pt, c, 12, aa)
            p.trace(pt - [0, 3], WHITE, 2.1, 0.55 * aa)
        for j in range(4):
            s = (f.dt * (0.33 if i % 2 == 0 else -0.26) + 0.24 * j + i * 0.13) % 1.0
            xx = round(s * (len(x) - 1))
            x0 = x[xx]
            y0 = yy + 17 * sin(theta[xx])
            p.halo(x0, y0, 63, c, aa * 0.97)
            p.dot(x0, y0, 6, WHITE, aa)
    p.txt("Ilustração dos pares trançados", 101, 856, 28, GRAY, aa, 600)


def boost(f):
    p = f.empty("DIAGRAMA FUNCIONAL   /   BOOST SÍNCRONO")
    n = f.num
    t = f.t
    a = f.a
    lo = f.cena == "boost1"
    q = f.phase
    cor = AQUA if lo else BLUE
    s = ler("elevador")
    ts = s["t"] * 1e6
    # Abertura e fechamento entre intervalos consecutivos.
    baixo = smooth(f.gtime / 0.24) if lo else 1.0 - smooth(f.gtime / 0.26)
    alto = 0 if lo else smooth((f.gtime - 0.285) / 0.28)
    clamp(f.phase)
    etapa = 1 if lo else 2
    p.cap(f"INTERVALO 0{etapa}   /   " + ("PQ17" if lo else "PQ16"), 98, 205, 657, cor, a)
    p.txt(
        {9: "Carregar XL2", 10: "Manter a saída", 11: "Abrir PQ17", 12: "Fechar PQ16", 13: "Somar tensões"}[
            n
        ],
        96,
        320,
        70,
        WHITE,
        a,
        800,
        maxw=609,
    )
    p.txt(
        {
            9: "A corrente cresce",
            10: "O capacitor alimenta a carga",
            11: "A corrente continua",
            12: "O nó de comutação sobe",
            13: "O indutor entrega energia",
        }[n],
        99,
        398,
        33,
        GRAY,
        a,
        600,
        maxw=562,
    )
    b = Grafico(p, 175, 544, 411, 183, (0.0, 4.0), (0.94, 1.56))
    b.eixo("tempo (µs)", "corrente em XL2 (A)", range(5), [1.0, 1.2, 1.4], f.b, 23, 1)
    b.shade(0.04 if lo else 2.46, 2.42 if lo else 4.0, cor, 0.115 * f.b)
    b.plot(ts, s["lxl2"], cor, 0.37 * f.b)
    tx = 0.047 + 2.376 * q if lo else 2.456 + 1.533 * q
    b.plot(ts, s["lxl2"], cor, f.b, tx)
    b.dot(tx, np.interp(tx, ts, s["lxl2"]), cor, f.b)
    b.marca(tx, WHITE, f.b)
    p.txt("Simulação", 101, 861, 22, GRAY, a, "mono")
    # Estágio simplificado com uma fonte de tensão na entrada.
    pos = 379
    neg = 770
    sw = 1166
    l = indutor(825, pos, 278, 6)
    ramo1 = [(742, 502), (742, pos), *l, (sw, pos)]
    ramo2 = [(sw, pos), (1196, pos)]
    ramo3 = [
        (1324, pos),
        (1699, pos),
        *resistor(1699, 493, 151, 5, 21),
        (1699, neg),
        (sw, neg),
        (742, neg),
        (742, 636),
    ]
    ramo4 = [(sw, pos), (sw, 513)]
    ramo5 = [(sw, 642), (sw, neg)]
    for pts in [ramo1, ramo2, ramo3, ramo4, ramo5]:
        p.trace(pts, SOFT, 4, 0.78)
    p.dot(742, 569, 67, GRAY, 1, 3.8)
    for y, sym in [(556, "+"), (609, "−")]:
        p.txt(sym, 742, y, 38, AQUA, 1, "bold", "c")
    p.txt("22 V", 741, 308, 42, AQUA, 1.0, 800, "c")
    p.txt("54 V", 1695, 307, 42, BLUE, 1.0, 800, "c")
    p.txt("XL2", 961, 263, 34, WHITE, 1.0, 800, "c")
    for i in range(5):
        w = 104 + i * 16
        p.trace(
            arco(962, 354, w, 0.56 * w),
            AQUA,
            2,
            (0.21 + 0.45 * abs(sin(i + t * 2.15))) * (0.2 + 0.8 * (q if lo else 1.0 - q)),
        )
    if n == 13:
        p.txt("−", 817, 329, 32, GOLD, a, "bold", "c")
        p.txt("+", 1110, 329, 32, GOLD, a, "bold", "c")
    p.halo(964, 364, 191, AQUA, 0.08 + 0.31 * (q if lo else 1 - q))
    p.txt("Carga", 1753, 577, 30, WHITE, 1, 700)
    capacitancia(p, 1486, 574.5, 391, BLUE, 1.0, 41)
    p.txt("C", 1548, 584, 26, BLUE, 1, "mono")
    chave(p, sw, 513, baixo, AQUA if lo else SOFT, pi * 0.5, 129)
    chave(p, 1196, pos, alto, SOFT if lo else BLUE, 0, 128)
    p.txt("PQ16", 1260, 257, 29, BLUE if not lo else GRAY, 1, "mono", "c")
    p.txt("PQ17", 1074, 577, 29, AQUA if lo else GRAY, 1, "mono", "r")
    # A linha animada dá o sentido da corrente convencional.
    p.fluxo([*ramo1, (sw, neg), (742, neg), (742, 636)], t, AQUA, baixo**3, 5, 105, 223)
    p.fluxo([*ramo1, *ramo2, *ramo3], t, BLUE, alto**3, 5, 101, 219)
    if lo:
        p.fluxo(
            [
                (1486, 563.5),
                (1486, pos),
                (1699, pos),
                *resistor(1699, 493, 151, 5, 21),
                (1699, neg),
                (1486, neg),
                (1486, 586),
            ],
            t,
            BLUE,
            0.93 * baixo,
            4,
            101,
            174,
        )
    p.dot(sw, pos, 8, WHITE)
    p.halo(sw, pos, 50, cor, 0.57)
    p.txt("Nó SW", 1153, 455, 25, cor, 1.0, 700, "r")
    p.txt("Energia no indutor", 931, 831, 27, GRAY, 1.0, 600, "c")
    medidor(p, 795, 859, 275, 9, 0.24 + 0.67 * (q if lo else 1.0 - q), AQUA, 0.97)


def pausa(f):
    p = f.empty("SIMULAÇÃO   /   INTERVALO AMPLIADO")
    s = ler("pausa")
    a = f.a
    ts = s["t"] * 1e9
    f.txt("Comandos de porta", "Tempo\nmorto", "Pausa usada no modelo", BLUE, 78, 202, 545, shade=False)
    p.txt("40 ns", 94, 703, 106, GOLD, f.e, 800)
    b = Grafico(p, 796, 244, 969, 477, (45.0, 312.0), (-0.06, 2.47))
    b.eixo("tempo relativo (ns)", "comando normalizado", [50, 100, 150, 200, 250, 300], [], a)
    b.shade(155.5, 195.5, GOLD, 0.136 * a)
    b.marca(155.5, GOLD, a)
    b.marca(195.5, GOLD, a)
    for i, (v, l, c) in enumerate([("glo", "PQ17", AQUA), ("ghi", "PQ16", BLUE)]):
        z = s[v] + 1.33 * (1.0 - i)
        y = 310 + 270 * i
        p.txt(l, 766, y + 23, 27, c, a, "mono", "r")
        b.plot(ts, z, c, a)
        b.dot(45 + 266 * f.u, np.interp(45 + 266 * f.u, ts, z), c, a)
    x, y = b.pos(175.5, 1.19)
    badge(p, "Ambas abertas", x, y + 7, GOLD, f.e, 28, centro=True)


def cap10(f):
    n = f.num
    k = f.cena
    a = f.a
    if k == "ramo":
        caminho_22(f)
    elif k == "poe":
        if n == 3:
            poe(f)
        else:
            f.photo(("53", 5.03 + f.dt * 0.88), (0.52, 0.646), 1.04, 0.054, (0, 0.007), "r", dim=0.13)
            f.txt(
                "Dentro do roteador",
                "Controle\ndas portas",
                "A fonte fornece os 54 V.",
                BLUE,
                77,
                201,
                614,
                shade=False,
            )
    elif k == "lm":
        f.cam("PU1", 27, -85, -59, 0.677, 0.464, turn=28, zoom=0.74, tilt=-12, focus=0.47)
        f.shine("PU1", BLUE, 0.34, 0.53)
        p = f.paint("MODELO 3D   /   TEXAS INSTRUMENTS")
        f.txt("PU1", "LM5121", "Elevador síncrono", BLUE, 85, 207, 630)
        p.line(102, 496, 553, 496, BLUE, 2, a)
        p.txt("Aplicação de referência", 100, 564, 30, GRAY, f.e, 600)
        p.txt("TI   /   PMP11422", 101, 636, 37, WHITE, f.e, "mono")
    elif k == "trio":
        if n == 6:
            f.cam((2.5, 23.5, 5.6), 72, -15, 61, 0.637, 0.438, turn=17, tilt=19, focus=0.12, alone=True)
            f.shine("PQ9 PQ17 PQ16", BLUE, 0.57, 0.55)
            f.shine("XL2", GOLD, 0.29, None)
            p = f.paint("MODELO 3D   +   FOTOGRAFIA")
            f.screen(5, 84, 148, 571, 652, (0.35, 0.325, 1.36 + 0.24 * f.i), "FOTO 05   /   FRENTE")
            f.label("XL2", "XL2", 1694, 723, GOLD, "Marcação 121", a=f.e)
        elif n == 7:
            f.cam("PQ9", 31, 170, 72, 0.666, 0.491, turn=21, tilt=13, focus=0.32, alone=True)
            f.shine("PQ9", AQUA, 0.48, 0.36)
            p = f.paint("MODELO 3D   +   MICROGRAFIA M09")
            f.screen(
                "M09",
                94,
                199,
                592,
                499,
                (0.51, 0.5, 1.07 + 0.15 * f.i),
                "M09   /   D011   N10R",
                AQUA,
                virar=True,
            )
            f.label("PQ9", "PQ9", 1750, 721, AQUA, "Desconexão provável")
            f.chip("Candidato  •  KWD011N10RH8", 117, 804, AQUA)
        else:
            f.cam((9.21, 23.5, 2.9), 43, -23, 65, 0.645, 0.49, turn=29, tilt=9, focus=0.32, alone=True)
            f.shine("PQ17", AQUA, 0.74, 0.38)
            f.shine("PQ16", BLUE, 0.74, None)
            f.shine("XL2", GOLD, 0.19, None)
            p = f.paint("MODELO 3D   +   MICROGRAFIA M08")
            f.screen("M08", 87, 185, 539, 451, (0.5, 0.5, 1.03), "M08   /   B030   N10R")
            f.label("PQ17", "PQ17", 1780, 294, AQUA, "Comando baixo")
            f.label("PQ16", "PQ16", 1779, 671, BLUE, "Comando alto")
            f.chip("Candidato  •  MTB030N10RH8", 95, 734)
    elif k in ("boost1", "boost2"):
        boost(f)
    elif k == "morto":
        pausa(f)
    else:
        raise KeyError(f.ref)


def razao(f):
    p = f.empty("CÁLCULO IDEAL   /   CONDUÇÃO CONTÍNUA")
    n = f.num
    d = RESULT["analitico"]["duty_boost"]
    a = f.a
    p.cap("CHAVE INFERIOR   /   PQ17", 99, 204, 830, AQUA, f.b)
    p.txt("Fração do período", 95, 313, 76, WHITE, f.b, 800, maxw=822)
    if n == 1:
        p.txt("Por quanto tempo\na chave conduz?", 100, 486, 61, GRAY, a, 700, spacing=1.25)
        p.txt("D   /   Razão cíclica", 101, 719, 34, AQUA, a, "mono")
    else:
        r = 625
        yc = 540
        p.txt("D  =  1  −", 107, yc + 28, 74, WHITE, a, 700)
        p.line(r - 143, yc, r + 163, yc, AQUA, 4.7, a)
        for i, s in enumerate(["entrada", "saída"] if n == 2 else ["22 V", "54 V"]):
            p.txt(s, r + 11, yc - 28 + 112 * i, 52, AQUA if i == 0 else BLUE, a, 800, "c")
        p.txt("Tensões em volts" if n == 2 else "D  =  0,5926", 101, 761, 44, GOLD, f.e, 700)
    x = 1350
    y = 515
    r = 269
    prog = ease(f.gtime / 2.6)
    p.dot(x, y, r, BLUE, 0.29 * f.b, 30)
    p.trace(arco(x, y, r, r, -pi / 2, -pi / 2 + pi * 2 * d * prog, 138), AQUA, 31, f.b)
    for j in range(50):
        theta = j * 2 * pi / 50 - pi * 0.5
        p.line(
            x + (r - 45) * cos(theta),
            y + (r - 45) * sin(theta),
            x + (r - 28) * cos(theta),
            y + (r - 28) * sin(theta),
            WHITE,
            2.0,
            0.46 * f.b,
        )
    theta = -pi / 2 + 2 * pi * (f.gtime * 0.326 % 1)
    cx = x + r * cos(theta)
    cy = y + r * sin(theta)
    p.halo(cx, cy, 55, WHITE, 0.46 * f.b)
    p.dot(cx, cy, 12, WHITE, f.b)
    p.txt("59,26%" if n == 3 else "D", x, y + 25, 85 if n == 3 else 127, WHITE, a, 800, "c")
    p.txt("Tempo ligado", x, y + 100, 33, AQUA, a, 700, "c")
    p.txt("1 período", x, 865, 30, GRAY, f.b, "mono", "c")


def rampa(f):
    p = f.empty("SIMULAÇÃO   /   NGSPICE")
    a = f.a
    d = ler("elevador")
    t = d["t"] * 1e6
    p.cap("XL2   /   250 kHz", 105, 197, 611, AQUA, a)
    p.txt("4 µs por ciclo", 96, 293, 71, WHITE, a, 800)
    b = Grafico(p, 210, 422, 1493, 317, (0.0, 12.0), (1.0, 1.5))
    b.eixo("tempo (µs)", "corrente (A)", range(13), [1.0, 1.1, 1.2, 1.3, 1.4, 1.5], a, 24, 1)
    for j in range(3):
        b.shade(j * 4 + 0.04, j * 4 + 2.42, AQUA, 0.097 * a)
        b.shade(j * 4 + 2.46, j * 4 + 4.0, BLUE, 0.081 * a)
    b.plot(t, d["lxl2"], GRAY, 0.34 * a)
    tx = 12 * f.u
    for j in range(3):
        for u, v, c in [(0.0, 2.42, AQUA), (2.41, 4.0, BLUE)]:
            sel = (t >= 4 * j + u) & (t <= 4 * j + v + 0.00625)
            b.plot(t[sel], d["lxl2"][sel], c, a, tx, 5.0)
    b.marca(tx, WHITE, a)
    b.dot(tx, np.interp(tx, t, d["lxl2"]), AQUA, a)
    for x, c, s in [(1119, AQUA, "PQ17"), (1467, BLUE, "PQ16")]:
        p.line(x, 262, x + 68, 262, c, 5, a)
        p.txt(s, x + 85, 272, 32, c, a, 700)


def cap11(f):
    g = f.g
    n = f.num
    k = f.cena
    a = f.a
    if k == "duty":
        razao(f)
    elif k == "rampa":
        rampa(f)
    elif k == "l121":
        if n == 5:
            f.cam("XL2", 38, -14, 49, 0.658, 0.46, turn=22, zoom=0.694, tilt=29, focus=0.37, alone=True)
            f.shine("XL2", GOLD, 0.11, 0.39)
            p = f.paint("MODELO 3D   /   VALOR ADOTADO")
            f.txt("XL2   /   Código 121", "120 µH", "Indutância de ensaio", AQUA, 102, 228, 594)
            p.txt("12 × 10 µH", 101, 614, 55, GOLD, f.e, 800)
            f.chip("Sem medição do exemplar", 103, 779, WHITE, a)
        else:
            p = f.empty("CÁLCULO IDEAL   /   ELEVAÇÃO")
            p.cap("XL2   /   VARIAÇÃO PICO A PICO", 95, 202, 910, AQUA, a)
            p.txt("Ondulação de corrente", 93, 303, 78, WHITE, a, 800)
            p.txt("22 V   ×   0,5926", 541, 501, 56, WHITE, a, 700, "c")
            p.line(126, 544, 957, 544, AQUA, 5, a)
            p.txt("120 µH   ×   250 kHz", 541, 630, 56, WHITE, a, 700, "c")
            p.txt("=", 1066, 593, 105, GRAY, a, 800, "c")
            p.txt("0,435 A", 1184, 598, 117, AQUA, f.e, 800)
            p.txt("Previsão ideal", 1194, 668, 35, GRAY, f.e, 700)
            p.txt("Modelo com perdas", 133, 819, 36, GRAY, f.e, 600)
            p.txt("0,443 A", 596, 820, 45, BLUE, f.e, 800)
            p.line(88, 744, 1775, 744, GRAY, 1, 0.31 * a)
    elif k == "shunt":
        if n == 7:
            p, xy, s = rear(f, "b07", 43.3, 11.6, 24, 0.486, 0.46, 0.792, pan=(-1.61, 0.1), shade=0.09)
            for j, id in enumerate(["PR22", "PR78"]):
                x, y = xy((PECAS[id]["x"], PECAS[id]["y"]))
                p.ret(x - 1.1 * s, y - 1.96 * s, 2.2 * s, 3.92 * s, AQUA, a * 0.89, 13, 4)
                p.callout(
                    (x, y),
                    id,
                    134 if not j else 1725,
                    259 if not j else 662,
                    sob(f, 0.88 + 0.35 * j),
                    AQUA,
                    "R060",
                    "l" if not j else "r",
                    f.t,
                )
        else:
            f.cam(
                (-9.35, 24.64, -2.4),
                17,
                12,
                -59,
                0.64,
                0.422,
                turn=-24,
                tilt=-13,
                zoom=0.76,
                focus=0.41,
                alone=True,
            )
            f.shine("PR22 PR78", WHITE, 0.1, 0.38)
            p = f.paint("MODELO 3D   /   R060")
            f.txt("Dois em paralelo", "30 mΩ", "Resistência equivalente", AQUA, 93, 187, 544)
            for x in [180, 457]:
                p.trace([(x, 497), *resistor(x, 551, 151, 5, 17), (x, 744)], AQUA, 4, a)
                p.txt("60 mΩ", x, 814, 32, WHITE, a, 700, "c")
            for y in [497, 744]:
                p.line(180, y, 457, y, AQUA, 4, a)
                p.dot(319, y, 7, WHITE, a)
    elif k == "kelvin":
        f.cam((-3.6, 26.4, -2.12), 29, 9, -68, 0.524, 0.47, turn=-13, tilt=-17, zoom=0.89, focus=0.13)
        f.shine("PU1 PR5 PR6 PR22 PR78", AQUA, 0.18, 0.47)
        p = f.paint("CIRCUITO DE LEITURA   /   PERCURSO PROPOSTO")
        for j, (pts, c, pino) in enumerate(
            [
                (["PR78.1", (43.36, 11.35), "PR5.1", "PR5.2", (48.15, 8.7), "PU1.4"], GOLD, "CSP"),
                (["PR78.2", (46.05, 10.05), "PR6.1", "PR6.2", (48.15, 9.50), "PU1.3"], AQUA, "CSN"),
            ]
        ):
            f.path(pts, c, p=ease(f.u * 1.38), w=3.5, dash=[10, 11], z=-2.32, a=a)
            f.label(
                pts[-1], pino, 1701, 763 if not j else 277, c, "Pino " + str(4 - j), a=sob(f, 0.96 + 0.34 * j)
            )
        f.chip("Medição diferencial", 114, 825, WHITE)
    elif k == "limite":
        if n == 10:
            g.only("PU1")
            g.cam(xyz("PU1", -2.1), 19 - 2 * f.i, -113 + 38 * f.i, -46 - 16 * f.i, 0.671, 0.478, 10, 57, 0.12)
            p = f.paint("CÁLCULO   /   LM5121   •   P. 7")
            f.txt("Limiar típico", "75 mV", "Entre os pinos CSP e CSN", AQUA, 101, 202, 655, shade=False)
            p.txt("75 mV  /  30 mΩ", 102, 591, 48, GRAY, f.e, 700)
            p.txt("2,5 A", 95, 741, 113, GOLD, f.e, 800)
        else:
            p = f.empty("ESTIMATIVA   /   CORRENTE DE PICO")
            f.txt(
                "Indutor XL2", "2,5 A", "Limiar típico estimado\ncom 30 mΩ.", GOLD, 125, 185, 582, shade=False
            )
            p.txt("O limite de saída\ndepende do circuito real.", 103, 692, 37, GRAY, f.e, 600, spacing=1.27)
            b = Grafico(p, 822, 274, 891, 453, (0, 8), (0, 3.0))
            b.eixo(
                "tempo (µs)",
                "corrente em XL2 (A)",
                [0, 2, 4, 6, 8],
                [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0],
                a,
                23,
                1,
            )
            b.hor(2.5, GOLD, a)
            badge(p, "Limiar típico", 1410, 322, GOLD, a, 29)
            d = ler("elevador")
            b.plot(d["t"] * 1e6, d["lxl2"], AQUA, a, 8 * ease(f.u * 1.35))
            badge(p, "Corrente simulada", 1064, 682, AQUA, a, 29)
    else:
        raise KeyError(f.ref)


def nova_carga(f):
    n = f.num
    t = f.t
    a = f.a
    p = f.empty("BANCADA VIRTUAL   /   127 V")
    s = 1 if n == 3 else 0
    r = smooth((f.dt - 0.79) / 0.68) if s else 0.0
    p.cap("DEGRAU DE CARGA", 99, 191, 705, BLUE, f.a)
    p.txt("Condições iniciais" if not s else "Mais corrente", 95, 298, 68, WHITE, a, 800, maxw=754)
    if not s:
        lista(
            f,
            [("Saída de 22 V", "44 Ω", AQUA), ("Saída de 54 V", "180 Ω", BLUE)],
            x=100,
            y=497,
            dy=127,
            w=566,
        )
        p.txt("Capacitores pré-carregados", 101, 773, 32, GRAY, a, 600)
    else:
        indicador(f, "Na saída de 54 V", ("0,50 A" if r > 0.5 else "0,30 A"), 94, 460, BLUE, a, sz=109)
        p.line(106, 644, 626, 644, GRAY, 2, a * 0.45)
        p.txt("Aos 1,5 ms", 103, 715, 41, GOLD, sob(f, 0.76), 700)
        p.txt("180 Ω em paralelo com 270 Ω", 103, 779, 28, GRAY, sob(f, 1.04), 600)
    for j, xx in enumerate([901, 1312, 1673]):
        y = 402
        yb = 740
        am = a if j != 2 or s else 0.0
        c = AQUA if not j else BLUE if j == 1 else GOLD
        if not j:
            p.txt("22 V", xx, 352, 36, c, am, 700, "c")
            p.line(xx - 99, y, xx + 99, y, c, 4, am)
            p.line(xx - 99, yb, xx + 99, yb, c, 4, am)
        elif j == 1:
            p.txt("54 V", xx, 352, 36, c, am, 700, "c")
            p.line(xx - 119, y, xx + 119 + 294 * s, y, c, 4, am)
            p.line(xx - 119, yb, xx + 119 + 294 * s, yb, c, 4, am)
        else:
            chave(p, xx, y, r, c, pi * 0.5, 76, am)
        pts = [(xx, y + 76 if j == 2 else y), *resistor(xx, 491, 151, 4, 22), (xx, yb)]
        p.trace(pts, GRAY, 4, am)
        p.fluxo(pts, t, c, am * (r if j == 2 else 1.0), 4.6, 92, 162 if j < 2 else 130)
        p.txt(["44 Ω", "180 Ω", "270 Ω"][j], xx, 818, 35, c, am, 800, "c")
        p.dot(xx, y, 7, WHITE, am)
        p.dot(xx, yb, 7, WHITE, am)
        if j != 2:
            p.txt("+", xx - 91, 454, 30, c, am, 700)
            p.txt("−", xx - 91, 710, 30, c, am, "bold")
        if s and j == 2:
            p.txt("Nova carga", xx, 350, 30, GOLD, a, 700, "c")
            p.halo(xx, y, 72, c, r * 0.47)


def queda(f):
    p = f.empty("SIMULAÇÃO   /   NGSPICE")
    n = f.num
    a = f.a
    data = ler("degrau_nominal")
    sr = RESULT["chaveamento"]["nominal"]
    t = data["t"] * 1000
    if n in (4, 5):
        u = f.phase
        tx = 1.43 + 1.97 * (0.23 * u + 0.77 * u * u)
        p.txt("A resposta dos 54 V", 91, 208, 72, WHITE, f.b, 800)
        b = Grafico(p, 185, 337, 1559, 400, (0.8, 4.0), (52.6, 54.2))
        b.eixo(
            "tempo (ms)",
            "tensão (V)",
            [1.0, 1.5, 2.0, 2.5, 3, 3.5, 4],
            [52.8, 53.2, 53.6, 54.0],
            f.b,
            24,
            1,
            1,
        )
        b.shade(1.50, 1.94658, GOLD, 0.064 * f.b)
        b.marca(1.50, GOLD, f.b)
        badge(p, "+ 0,20 A", b.pos(1.50, 54.0)[0], 301, GOLD, f.b, 28, centro=True)
        b.plot(t, data["out54"], BLUE, 0.325 * f.b, w=3.3)
        b.plot(t, data["out54"], BLUE, f.b, tx, 4.6)
        v = np.interp(tx, t, data["out54"])
        b.dot(tx, v, BLUE, f.b)
        b.marca(tx, WHITE, 0.57 * f.b)
        p.txt("MÍNIMO" if n == 5 else "TENSÃO NA SAÍDA", 1538, 167, 22, GRAY, a, "mono", "r")
        p.txt(
            "52,85 V" if n == 5 else formatar(v, 2) + " V",
            1814,
            193,
            55,
            GOLD if n == 5 else BLUE,
            a,
            "mono",
            "r",
        )
        if n == 5:
            tm = 1.0e3 * sr["out54"]["tempo_minimo_s"]
            vm = sr["out54"]["min_degrau"]
            x, y = b.pos(tm, vm)
            b.dot(tm, vm, GOLD, a)
            p.callout((x, y), "52,85 V", 1340, 647, a, GOLD, "Mínimo em 1,95 ms", "r", f.t)
        else:
            b.hor(54.0, GRAY, 0.53 * a)
    elif n == 6:
        p.txt("O primeiro estágio também responde", 92, 212, 67, WHITE, a, 800)
        for i, (nome, cor, lab, lim, levels) in enumerate(
            [
                ("out54", BLUE, "Saída de 54 V", (52.7, 54.15), [52.9, 53.4, 53.9]),
                ("out22", AQUA, "Saída de 22 V", (21.57, 22.14), [21.6, 21.8, 22.0]),
            ]
        ):
            b = Grafico(p, 224, 314 + i * 290, 1488, 177, (0, 8), lim)
            b.eixo("tempo (ms)" if i else "", lab, range(9) if i else [], levels, a, 24, 1)
            b.marca(1.50, GOLD, a)
            b.plot(t, data[nome], cor, a, w=3.1)
            tx = 0.18 + 7.8 * f.i
            b.marca(tx, WHITE, a)
            b.dot(tx, np.interp(tx, t, data[nome]), cor, a)
    else:
        p.cap("RESULTADOS   /   6 A 8 ms", 101, 204, 720, WHITE, f.b)
        p.txt("Médias", 94, 317, 78, WHITE, f.b, 800)
        for i, (nome, cor, lab, lim, levels) in enumerate(
            [
                ("out22", AQUA, "Saída de 22 V", (21.53, 22.14), [21.6, 21.8, 22.0]),
                ("out54", BLUE, "Saída de 54 V", (52.7, 54.15), [52.9, 53.4, 53.9]),
            ]
        ):
            y = 431 + 227 * i
            am = f.b if i == 0 else lev(f, (CAPS[12][7]["inicio"] - f.item["a"]) / FPS)
            b = Grafico(p, 785, 240 + i * 329, 946, 199, (0, 8), lim)
            b.eixo("tempo (ms)" if i else "", lab, range(9) if i else [], levels, f.b, 24, 1)
            b.shade(6.0, 8.0, cor, 0.17 * am)
            b.plot(t, data[nome], cor, 0.36 * f.b, w=3.0)
            m = t >= 6.0
            b.plot(t[m], data[nome][m], cor, am, w=3.1)
            b.hor(sr[nome]["media"], WHITE, 0.68 * am)
            indicador(f, lab, formatar(sr[nome]["media"], 2) + " V", 97, y, cor, am, sz=87)
            tx = 6 + 2 * (f.phase * 2 % 1)
            b.dot(tx, np.interp(tx, t, data[nome]), cor, am)


def compara(f):
    p = f.empty("MESMO MODELO   /   DOIS SIMULADORES")
    a = f.a
    cool = f.b
    p.cap("CENÁRIO NOMINAL   /   127 V", 95, 187, 951, BLUE, cool)
    p.txt("Conferência numérica", 90, 286, 68, WHITE, cool, 800)
    tab = RESULT["comparacao"]
    cols = [
        ("v22avg", "Média de 22 V", " V", 4),
        ("v54avg", "Média de 54 V", " V", 4),
        ("v54min", "Mínimo no degrau", " V", 4),
        ("ipk", "Pico em XL2", " A", 4),
    ]
    for j, (x, tx, c) in enumerate(
        [(109, "GRANDEZA", GRAY), (907, "ngspice", AQUA), (1374, "LTspice", BLUE), (1780, "DIFERENÇA", GRAY)]
    ):
        p.txt(tx, x, 381, 30, c, cool, 800, "r" if j else "l")
    p.line(105, 408, 1778, 408, GRAY, 1.6, cool * 0.45)
    for i, (nome, tag, un, dec) in enumerate(cols):
        v = tab[nome]
        y = 469 + 82 * i
        ak = lev(f, 0.5 + i * 0.47, 0.61)
        p.txt(tag, 110, y, 35, WHITE, ak, 600)
        for j, (x, k, c) in enumerate(
            [(907, "ngspice", AQUA), (1374, "ltspice", BLUE), (1780, "diferenca_pct", GRAY)]
        ):
            txt = formatar(abs(v[k]), dec) + (un if j < 2 else "%")
            p.txt(txt, x, y, 37, c, ak, "mono", "r")
        p.line(105, y + 23, 1778, y + 23, GRAY, 1, 0.19 * ak)
    if f.num == 9:
        p.txt("Quatro das oito grandezas comparadas", 108, 824, 28, GRAY, a, 600)
    else:
        p.line(107, 815, 161, 815, GOLD, 4, a)
        p.txt("Os dois ensaios usam as mesmas hipóteses de controle e de T1.", 188, 827, 32, GOLD, a, 700)


def resposta_ti(f):
    p = f.empty("SIMULAÇÃO   /   NGSPICE")
    a = f.a
    p.cap("DEGRAU DE CARGA   /   180 Ω PARA 108 Ω", 96, 166, 1200, GOLD, a)
    p.txt("Dois modelos para o elevador", 92, 254, 66, WHITE, a, 800)
    tempo = 1.35 + 3.06 * ease(f.u * 1.34)
    for i, (nome, explicacao, dados, chave, cor) in enumerate([
        ("Controle simplificado","Dois estágios simulados",ler("degrau_nominal"),"out54",BLUE),
        ("LM5121 da TI","Entrada ideal de 22 V",ler("lm_carga",True),"v54_V",AQUA),
    ]):
        x = 102 + 890 * i
        t, v = dados["tempo_s"] * 1e3, dados[chave]
        p.txt(nome, x, 345, 41, cor, a, 800)
        p.txt(explicacao, x, 395, 28, GRAY, a, 600)
        minimo = np.min(v) if i else RESULT["chaveamento"]["nominal"]["out54"]["min_degrau"]
        p.txt(formatar(minimo, 3) + " V", x + 792, 365, 42, WHITE, sob(f, 1), "mono", "r")
        b = Grafico(p, x+87, 484, 704, 229, (1.35, 4.41), (52.69, 54.34))
        b.eixo("tempo (ms)","saída (V)",[1.5, 2.5, 3.5, 4.4],[52.8, 53.4, 54.0],a,23,1,1)
        b.marca(1.50,GOLD,a)
        b.plot(t, v, cor, .28*a, w=3.4)
        b.plot(t, v, cor, a, tempo, w=4.4)
        b.dot(tempo, np.interp(tempo, t, v), cor, a)
        tm = np.argmin(v)
        b.dot(t[tm], v[tm], GOLD, sob(f, 1.0), r=6.5)
    p.txt("Mínimos destacados em amarelo    /    Saídas pré-carregadas", 960, 850, 28, GRAY, a, 600, "c")


def cap12(f):
    n = f.num
    g = f.g
    k = f.cena
    if n == 1:
        g.cam((-0.4, 2.5, 7.0), 219 - 29 * f.i, -42 + 37 * f.i, 48 - 7 * f.i, 0.642, 0.47, 0, 59, 0.04)
        f.shine("XC1 XC2 XC3 XC4 PC5 PC64", BLUE, 0.49, 0.52)
        f.paint()
        f.txt("Experimento virtual", "Dois estágios", "Entrada de 127 V a 60 Hz", BLUE, 75, 217, 617)
        lista(
            f,
            [("Primário", "65 kHz", GOLD), ("Elevador", "250 kHz", AQUA), ("Duração", "8 ms", WHITE)],
            x=105,
            y=570,
            w=485,
        )
    elif k in ("ensaio", "passo"):
        nova_carga(f)
    elif k in ("queda", "reflexo", "medias"):
        queda(f)
    elif k == "comparacao":
        compara(f)
    elif k == "fabricante":
        resposta_ti(f)
    elif k == "conclusao":
        f.photo(("56", 6.6 + f.dt * 0.86), (0.5, 0.5), 1.06, 0.06, (0.02, 0.04), "r", dim=0.17)
        f.txt(
            "Limite do ensaio",
            "Placa real",
            "Resposta à carga ainda\nsem medição.",
            GOLD,
            95,
            247,
            704,
            shade=False,
        )
        f.chip("Dados calculados por simulação", 98, 664, GOLD)
    else:
        raise KeyError(f.ref)


def separa(f):
    g = f.g
    u = f.u
    q = f.q
    a = 1.0 - smooth((u - 0.04) / 0.83)
    g.cam((0.0, 0.0, 5.7 + a * 7), 189 + a * 84, 36 - 59 * q, 27 + 23 * q, 0.526, 0.462, 0, 65, 0.028)
    g.opened(a)
    g.bobinas()
    for tag, dz in [
        ("faixa", 29),
        ("ferrite_superior", 17),
        ("isolamento", 12),
        ("folha", 8),
        ("N4", 5),
        ("N3", 2.6),
    ]:
        g.move("T1/" + tag, (0.0, 0.0, dz * a))
    f.paint("MODELO 3D   /   REVISÃO 09")
    f.tag("11-03259-07", "A fonte do UniFi Dream Router")


def trajeto(f):
    n = f.num
    g = f.g
    t = f.t
    g.cam((1.0, -0.5, 6.32), 179 - 16 * f.q, -25 + 42 * f.q, 48 + 17 * f.q, 0.494, 0.449, 0, 63, 0.028)
    if n == 2:
        f.shine("J1 MOV1 XF1 C23 XL1 XC5 XBR1 XC1 XC2", ORANGE, 0.48, 0.29)
        cor = ORANGE
        lab = "Filtro, ponte e barramento"
        pts = [(54, -2, 7), "J1", "C23", "XL1", "XBR1", "XC2", "XC1"]
    elif n == 3:
        f.shine("T1 XQ1", GOLD, 0.54, 0.25)
        f.shine("XC3 XC4", AQUA, 0.52, None)
        lab = "Flyback e controle óptico"
        cor = GOLD
        pts = ["XC1", "XQ1", "T1", (-28.0, 15.5, 18.7), "XC4"]
    else:
        f.shine("J3", AQUA, 0.42, 0.27)
        f.shine("XL2 PQ9 PQ17 PQ16 PC64 PC5 XJ2", BLUE, 0.61, None)
        lab = "Elevação e saída de 54 V"
        cor = BLUE
        pts = ["XC4", "PQ9", "XL2", "PQ16", "PC64", "PC5", "XJ2"]
    p = f.paint("FLUXO FUNCIONAL   /   MODELO 3D")
    f.path(pts, cor, 245, ease(f.u * 1.32), f.a, space=113, w=5.1, dash=[15, 9])
    f.tag(f"{n - 1:02d}   /   Caminho da energia", lab, cor)
    if n == 3:
        start = g.point("XC4")
        end = g.point("XQ1")
        p.fluxo(bezier(start, (24, 173), (88, 476), end), t, AQUA, f.e, 3.2, 89, 199, dash=[10, 8])
        badge(p, "Sinal de retorno", 163, 467, AQUA, f.e, 27)


def encerramento(f):
    g = f.g
    g.cam((1, 1, 7), 207 - 19 * f.i, -26 + 22 * f.i, 48 - 12 * f.i, 0.692, 0.469, 0, 65, 0.03)
    g.hide("/chicote")
    g.lum = 1.14
    g.grid = 0.49
    p = f.paint()
    f.header = False
    p.dark("l", 0.95, 0.53)
    p.cap("FONTE DO UNIFI DREAM ROUTER", 102, 183, 759, GOLD, f.a)
    p.txt("Por dentro\nda fonte", 94, 326, 110, WHITE, f.a, 800, spacing=1.06)
    p.line(104, 517, 672, 517, GOLD, 3, f.a, ease(f.dt / 1.61))
    p.txt("Modelo 3D   /   Esquema   /   Simulações", 100, 605, 32, WHITE, f.a, 700, maxw=757)
    p.txt("github.com/tarikdsm/", 103, 734, 28, GRAY, f.a, "mono")
    p.txt("Placa_potencia_DM", 103, 792, 40, GOLD, f.a, "mono")
    p.txt("11-03259-07   /   R09", 1808, 831, 27, GRAY, f.a, "mono", "r")


def cap13(f):
    g = f.g
    n = f.num
    k = f.cena
    a = f.a
    t = f.t
    if k == "revisao":
        separa(f)
    elif k == "resumo":
        trajeto(f)
    elif k == "pendencias":
        abertos = [p for p, dado in PADS.items() if dado["grade"] == "-"]
        corpos = sum(PECAS[p.split(".")[0]]["status"] == 1 for p in abertos)
        if n == 5:
            g.cam(
                (-4.0, -1.0, -1.87), 183 - 25 * f.i, -15 + 22 * f.i, -59 - 11 * f.i, 0.679, 0.462, 0, 75, 0.06
            )
            g.hide("/chicote")
            g.params[:, 4, 1] = 0.64
            p = f.paint("MODELO 3D   /   LACUNAS")
            f.txt(
                "Inventário",
                f"{len(PECAS)} posições",
                f"{len(PADS)} terminais no desenho",
                GOLD,
                74,
                226,
                571,
            )
            lista(
                f,
                [
                    ("Com rede atribuída", str(len(PADS) - len(abertos)), AQUA),
                    ("Em aberto", str(len(abertos)), GOLD),
                ],
                x=104,
                y=579,
                dy=74,
                w=527,
            )
            p.txt("Inclui trechos locais e hipóteses", 104, 771, 28, GRAY, a, 600)
            for ref in abertos:
                x, y = g.point(ref)
                circle(p, x, y, 5.43, t * 0.57, GOLD, f.e, 2.27)
        elif n == 6:
            f.cam("U4", 23, -29, -61, 0.654, 0.457, turn=39, zoom=0.79, tilt=-15, focus=0.32, alone=True)
            f.shine("U4", GOLD, 0.23, 0.47)
            p = f.paint("MODELO 3D   +   MICROGRAFIA M01")
            f.screen("M01", 90, 156, 576, 486, (0.52, 0.5, 1.05 + 0.08 * f.i), "M01   /   uP9307PSAA")
            f.label("U4", "U4", 1759, 739, GOLD, "Pinos 4, 9 e 10 em aberto")
            f.chip(f"{corpos} terminais em peças montadas", 99, 747, GOLD)
            for j in ["4", "9", "10"]:
                x, y = g.point("U4." + j, -2.16)
                circle(p, x, y, 22, t * 0.58, GOLD, f.e, 3.1)
        else:
            g.cam(
                (-30.0, -19.0, -2.0 + 13 * f.i),
                59 - 11 * f.i,
                -32 + 44 * f.i,
                -63 + 121 * f.i,
                0.681,
                0.464,
                0,
                61,
                0.12,
            )
            f.shine("XG1", BLUE, 0.62, 0.31)
            f.shine("XQ1", GOLD, 0.46, None)
            p = f.paint()
            f.txt("XQ1   /   Primário", "Ligações\nocultas", "Três soldas sob a resina", GOLD, 79, 226, 511)
            f.chip("Pinagem proposta", 105, 662, BLUE)
    elif k == "final":
        if n == 8:
            g.only("T1")
            g.hide("T1/isolamento T1/faixa T1/ferrite_superior T1/ferrite_inferior T1/T1_BLACK T1/T1_WHITE")
            g.bobinas()
            g.cam((-28.0, -4.8, 6.8), 64 - 11 * f.i, -14 + 32 * f.i, 31 - 14 * f.i, 0.642, 0.449, 0, 61, 0.11)
            f.shine("T1/folha T1/T1_YELLOW", GOLD, 0.65, 0.45)
            p = f.paint("MODELO 3D   /   FUNÇÃO PROVÁVEL")
            f.txt(
                "O terceiro fio",
                "Blindagem",
                "Folha de cobre ligada ao\nretorno do primário",
                GOLD,
                78,
                239,
                608,
                shade=False,
            )
            fio(f, "YELLOW", GOLD, a=a)
            f.label(YLW, "T1_YELLOW", 1751, 744, GOLD, a=f.e)
        else:
            g.cam((-27, 15, 13), 47 + 26 * f.i, 167 + 29 * f.i, 43 + 17 * f.i, 0.67, 0.444, 0, 61, 0.15)
            f.shine("T1/T1_WHITE T1/T1_BLACK", WHITE, 0.07, 0.36)
            p = f.paint("MODELO 3D   +   SIMULAÇÃO")
            f.txt("Secundário", "O par de fios", "A   /   Branco        B   /   Preto", AQUA, 75, 203, 603)
            d = ler("fly_nominal")
            b = Grafico(p, 125, 541, 533, 201, (0.0, 30.77), (-6.0, 76.0))
            b.hor(0, GRAY, a)
            b.plot(d["t"] * 1e6, d["bruto"], WHITE, a, w=3.0)
            b.plot(d["t"] * 1e6, d["ret-sw"], AQUA, a, 30.77 * ease(f.u), w=3.5)
            p.txt("Tensão relativa ao secundário", 123, 809, 24, GRAY, a, 600)
            fio(f, "BLACK", AQUA, ease(f.palavra * 0.72), f.e)
    elif k == "creditos":
        encerramento(f)
    else:
        raise KeyError(f.ref)
