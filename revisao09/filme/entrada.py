"""Capítulos 01–04. Inspeção, filtro e retificador."""

import math
from math import atan2, cos, pi, sin

import numpy as np
import skia as sk
from arte import GRAY, NAVY, RECT, SOFT, WHITE, ease, formatar, inter, ler, pg
from grafia import (
    BLK,
    INTERNO,
    WHT,
    YLW,
    Grafico,
    badge,
    capacitancia,
    circle,
    diodo,
    fio,
    gate,
    girada,
    indutor,
    lev,
    lista,
    medidor,
    microscopio,
    pulso,
    real,
    rear,
    resistor,
    rotas,
    seno,
    sob,
)
from motor import AQUA, BLUE, GOLD, ORANGE, RED, T1, clamp, mix, smooth, xyz
from planos import CAPS, FPS


def cap1(f):
    g = f.g
    k = f.cena
    n = f.num
    t = f.t
    a = f.a
    q = f.q
    if k == "intro":
        g.cam(
            (-29 + 3 * q, 14.2, 14.2),
            mix(40, 27, q),
            165 + 31 * q,
            37 + 20 * q,
            0.51,
            0.47,
            -9 + 7 * q,
            65,
            0.35,
        )
        f.shine("T1/T1_WHITE T1/T1_BLACK", WHITE, 0.09, 0.36)
        p = f.paint()
        f.header = False
        p.cap("POR DENTRO DA FONTE", 92, 100, 750, GOLD, gate(t, 0.55, 4.8, 0.6), 28)
        f.label(WHT, "Branco", 1692, 365, WHITE, a=lev(f, 2.1))
        f.label(BLK, "Preto", 245, 658, BLUE, a=lev(f, 3.6))
    elif k == "ouro":
        g.cam((-19.8, -16.6, 4.5), mix(33, 24, q), 24 - 30 * q, 38 + 14 * q, 0.54, 0.47, 4, 62, 0.46)
        f.shine("T1/T1_YELLOW", GOLD, 1.1, 0.46)
        p = f.paint()
        f.header = False
        fio(f, "YELLOW", GOLD, smooth((f.dt - 0.6) / 2.4), a * 0.8)
        f.label(YLW, "Dourado", 1637, 285, GOLD, "T1_YELLOW", a=sob(f, 1.5))
        f.screen(4, 88, 164, 534, 632, (0.45, 0.428, 1.36), "FOTO  04   /   SOB A COLA", GOLD, sob(f, 1.17))
    elif k == "pergunta":
        f.cam((-26.9, -0.5, -2), 104, -5, -76, 0.48, 0.45, turn=10, zoom=0.91, tilt=-11)
        g.hide("/chicote")
        p = f.paint("MODELO 3D   /   VERSO")
        f.label("T1.A", "T1_WHITE", 128, 690, WHITE, a=sob(f, 0.15))
        f.label("T1.B", "T1_BLACK", 1690, 696, BLUE, a=sob(f, 0.41))
        f.label("T1.C", "T1_YELLOW", 1690, 263, GOLD, "Qual é a função?", a=sob(f, 1.75))
    elif k == "voo":
        g.only(INTERNO + " T1/folha")
        g.bobinas()
        g.cam(T1, 43 - 5 * q, -40 + 100 * q, 30 - 22 * q, 0.68, 0.452, -22 + 8 * q, 56, 0.05)
        g.grow("T1/folha", ease((f.dt - 0.38) / (f.dur * 0.75)))
        f.shine("T1/folha", ORANGE, 0.56, 0.72)
        p = f.paint("RECONSTRUÇÃO   /   INTERIOR DE T1")
        f.txt("Blindagem provável", "6 mm", "Largura da folha de cobre", sz=124, y=327, w=572, shade=False)
    elif k == "foto":
        p = real(f, 1, 0.545, 0.547, 1.04, dx=0.04, inc=0.26, side="")
        p.dark("l", 0.97, 0.59)
        f.txt(
            "Ubiquiti   /   11-03259-07",
            "Por dentro\nda fonte",
            "UniFi Dream Router",
            sz=105,
            y=235,
            w=713,
            shade=False,
        )
        p.line(103, 650, 592, 650, GOLD, 4, a, ease(f.dt * 0.77))
        x = max(0, min(1 - 1 / (1.04 + q * 0.26), 0.545 + 0.04 * q - 0.5 / (1.04 + q * 0.26)))
        y = max(0, min(1 - 0.75 / (1.04 + q * 0.26), 0.547 - 0.75 * 0.5 / (1.04 + q * 0.26)))
        p.callout(
            ((0.744 - x) * 1920 * (1.04 + q * 0.26), (0.598 - y) * 1440 * (1.04 + q * 0.26)),
            "Entrada",
            1815,
            296,
            f.e,
            ORANGE,
            "Rede elétrica",
            "r",
            t,
        )
    elif k == "saidas":
        f.cam((31.5, 30.2, 7.42), 48, 33, 55, 0.496, 0.46, turn=-23, tilt=8, focus=0.21)
        f.shine("J3", AQUA, 0.53, 0.48)
        f.shine("XJ2", BLUE, 0.64, None)
        p = f.paint()
        f.label("J3", "22 V", 188, 375, AQUA, "J3   /   Inclinado", a=lev(f, 0.49))
        f.label("XJ2", "54 V", 1715, 723, BLUE, "XJ2   /   Reto", a=lev(f, 1.32))
    elif k == "promessa":
        tau = f.phase
        g.cam(
            (1, 1, 6),
            mix(182, 216, smooth(tau * 2)),
            mix(-28, 19, f.q),
            mix(49, 31, f.q),
            0.565,
            0.49,
            0,
            62,
            0.037,
        )
        g.opened(smooth((tau - 0.12) * 2.3) * smooth((0.972 - tau) * 2.3))
        if n == 8:
            f.shine("J3 XC3 XC4", AQUA, 0.79, 0.47)
            f.shine("PC5 PC64 XJ2 XL2", BLUE, 0.76, None)
        p = f.paint("MODELO 3D" if n == 7 else "MODELO 3D   +   SIMULAÇÃO")
        if n == 7:
            f.tag("01   /   A montagem", "Da entrada ao transformador")
        else:
            f.tag("02   /   Simulação", "Uma mudança de carga", BLUE)
            d = ler("degrau_nominal")
            p.campo(90, 169, 545, 240, a, BLUE)
            p.txt("SAÍDA   /   54 V", 126, 223, 27, BLUE, a, "mono")
            b = Grafico(p, 126, 254, 464, 120, (0, 8), (52.7, 54.4))
            tt = 8 * ease(f.u)
            b.plot(d["t"] * 1e3, d["out54"], BLUE, a, tt)
            b.dot(tt, np.interp(tt, d["t"] * 1e3, d["out54"]), BLUE, a)
    elif k == "alerta":
        g.only("XC1 XC2 XBR1 PCI XL1 T1 XQ1 C17 XC5 C23 J1 Fixacao")
        g.cam((-4, -13.5, 13.3), 87 - 24 * q, -29 + 47 * q, 43 - 18 * q, 0.69, 0.46, 0, 65, 0.16)
        f.shine("XC1 XC2", RED, 0.54 + 0.24 * sin(t * 2.2), 0.18)
        p = f.paint("SEGURANÇA   /   MODELO 3D")
        f.txt("Atenção", "Alta tensão", "Demonstração virtual", RED, 86, 224, 607, True)
        p.line(102, 483, 614, 483, RED, 2, 0.76 * f.b)
        p.txt(
            "Risco de choque elétrico." if n == 9 else "Pode haver carga residual.\nNão toque nos terminais.",
            99,
            551,
            38,
            WHITE,
            a,
            700,
            spacing=1.33,
        )
        if n == 10:
            f.label("XC1", "400 V", 1780, 450, RED, "Tensão nominal de XC1", a=lev(f, 6.0))
    else:
        raise KeyError(f.ref)


def cap2(f):
    g = f.g
    k = f.cena
    n = f.num
    a = f.a
    q = f.q
    if k == "arquivo":
        p = f.photo(("56", 1.72 + f.dt), (0.54, 0.495), 1.1, 0.083, (0.022, 0.022), "", dim=0.06)
        f.tag("11-03259-07   /   Fonte do UDR", "Lado dos componentes")
    elif k == "verso":
        f0 = smooth(f.u / 0.75)
        g.cam((0, 0, 3.7 - 5.5 * f0), 196 - 44 * f0, -14 + 14 * f0, 48 - 138 * f0, 0.49, 0.477, 0, 69, 0.035)
        p = f.paint("MODELO 3D")
        if f.u > 0.74:
            p.photo(
                "b07",
                0.49 * 1920 - 960 / 152 * 100,
                1080 * 0.477 - 960 / 152 * 75,
                1920 / 152 * 100,
                1920 / 152 * 75,
                a=smooth((f.u - 0.74) / 0.15),
                r=19,
            )
            f.source = "FOTO 07   /   VERSO"
        f.tag("Face das soldas", "O desenho do cobre")
    elif k == "registro":
        p, xy, sc = rear(f, "b07", 22.2, 22.4, 44.2, 0.50, 0.43, 0.97, pan=(-0.57, 0.66), shade=0.13)
        swap = smooth((f.phase - 0.45) / 0.38)
        if swap > 0.0:
            x = 1920 * (1 - swap)
            p.c.save()
            p.c.clipRect(RECT(x, 0, 1920, 1080))
            p.photo("b08", *xy((0, 75)), 100 * sc, 75 * sc)
            p.ret(0, 0, 1920, 1080, NAVY, 0.115)
            p.grad(0, 0, 1920, 190, [(0, NAVY, 0.89), (1, NAVY, 0)], True)
            p.c.restore()
            p.grad(x - 5, 0, 110, 1080, [(0, BLUE, 0.37), (1, BLUE, 0)])
            p.line(x, 0, x, 1080, BLUE, 3, f.b)
            f.source = "FOTOGRAFIAS  07  +  08   /   ALINHAMENTO"
        for i, (source, col, r) in enumerate(
            [((5.1, 16.65), GOLD, 3.48), ("T1.A", WHITE, 2.18), ("T1.B", BLUE, 2.18)]
        ):
            x0, y0 = xy(source)
            r *= sc
            aa = lev(f, 0.27 + i * 0.78)
            circle(p, x0, y0, r, f.gtime * 0.55, col, aa, 4)
            for u in range(4):
                vec = np.array([cos(pi * 0.5 * u), sin(pi * 0.5 * u)])
                p.trace([(x0, y0) + vec * v for v in [r * 0.8, r * 1.20]], col, 2.8, aa)
        if n == 3:
            f.chip("01  /  Furo", 107, 218, GOLD)
            f.chip("02  /  T1_WHITE", 608, 218, WHITE, sob(f, 1.0))
            f.chip("03  /  T1_BLACK", 1170, 218, BLUE, sob(f, 1.78))
        else:
            pts = [xy(q) for q in ["T1.B", (29.85, 21.7), (27.25, 24.3), (27.25, 26.03)]]
            p.fluxo(pts, f.t, BLUE, sob(f, 1.58), 4, 90, 109, smooth((f.dt - 1.55) / 1.12))
            p.callout(pts[-1], "Até D6", 1740, 335, sob(f, 2.21), BLUE, "Cobre aparente", "r", f.t)
            f.chip("FOTO 07  +  FOTO 08", 104, 193, BLUE)
    elif k == "micro":
        p, xy, s = rear(f, "b07", 49, 11.2, 42, 0.52, 0.38, 0.70, pan=(3, -0.66), shade=0.11)
        x, y = xy((53.05, 7.58))
        p.ret(x - 2.98 * s, y - 3.88 * s, 5.96 * s, 7.76 * s, BLUE, 0.89 * a, 13, 3.3)
        p.callout((x + 2.99 * s, y), "PU1", 1742, 333, a, BLUE, "20 terminais laterais", "r", f.t)
        f.chip("FACE INFERIOR", 104, 174)
    elif k == "pu":
        p = f.empty("MICROGRAFIA   /   M05")
        girada(p, "M05", 461, -177, 1588, 1440, 0.49, 0.536, 1.02 + 0.115 * q, 136)
        p.grad(370, 0, 452, 1080, [(0, NAVY, 1), (1, NAVY, 0)])
        p.grad(0, 0, 1920, 205, [(0, NAVY, 0.79), (1, NAVY, 0)], True)
        f.txt("Texas Instruments", "LM5121", "Controlador do elevador", sz=111, w=592, y=303)
        p.line(102, 553, 563, 553, BLUE, 3, a, ease(f.dt))
        p.txt("Saída de 54 V", 101, 631, 43, BLUE, f.e, 700)
    elif k == "modelagem":
        g.cam((0, 1.0, 4), 204 - 16 * q, -36 + 38 * q, 23 + 14 * q, 0.637, 0.49, 0, 63, 0.005)
        g.opened(0.25 + 0.75 * sin(f.u * pi))
        p = f.paint()
        f.txt("Dois lados", "106", "componentes montados", sz=152, w=530, y=228)
        lista(f, [("Frente", "26", GOLD), ("Verso", "80", BLUE)], y=611, w=445, dy=68)
    elif k == "mapa":
        f.cam((-26.3, 18.3, -2.2), 56, 8, -74, 0.598, 0.44, turn=-12, zoom=0.83, tilt=-9)
        g.params[:, 4, 1] = 0.39
        p = f.paint("MODELO 3D   /   EVIDÊNCIAS")
        rotas(
            f,
            "RET_SW",
            BLUE,
            ease(f.u * 2.5),
            a,
            "B",
            True,
            lambda u, v: u[0] > 25 and v[0] > 25 and u[1] < 26.04,
        )
        pt = [f.g.point("T1.A")] + [
            g.proj((x - 50, 37.5 - y, -1.77))
            for x, y in [(18.25, 16.92), (21.26, 13.91), (22.46, 12.71), (22.46, 10.42)]
        ]
        p.trace(pt, GOLD, 16, f.e * 0.16, smooth((f.palavra + 0.45) / 1.2))
        p.trace(pt, GOLD, 6, f.e, smooth((f.palavra + 0.45) / 1.2), [12, 14])
        p.campo(83, 218, 500, 276, a, BLUE)
        p.cap("LEITURA DAS TRILHAS", 114, 279, 412, GRAY, a, 24)
        for i, (c, lab, xx) in enumerate([(BLUE, "Cobre aparente", a), (GOLD, "Ligação proposta", f.e)]):
            yy = 352 + 78 * i
            p.line(118, yy - 10, 218, yy - 10, c, 5.6, xx, dash=[10, 12] if i else None)
            p.txt(lab, 249, yy, 32, WHITE, xx, 700, maxw=298)
    elif k == "resina":
        p = f.empty("FILMAGEM   /   VERSO")
        f.screen(
            ("wa", 9.35 + f.dt * 0.81), 839, 119, 871, 758, (0.50, 0.56, 1.02), "REGIÃO DO PRIMÁRIO", a=1
        )
        f.txt(
            "Três soldas cobertas",
            "Resina",
            "XG1   /   Sobre os pinos de XQ1",
            sz=100,
            w=626,
            y=307,
            shade=False,
        )
        f.screen(21, 96, 579, 566, 278, (0.49, 0.331, 1.19), "FOTO 21", a=f.e)
    elif k == "viagem":
        tau = smooth(f.u * 1.34)
        g.cam(
            inter((0, 0, 0), (37, -4, 8), tau),
            mix(175, 69, tau),
            15 - 42 * q,
            -62 + 115 * tau,
            0.536,
            0.48,
            0,
            64,
            0.07,
        )
        f.shine("J1", ORANGE, 0.56, 0.57)
        p = f.paint()
        f.label("J1", "Entrada", 169, 346, ORANGE, "Dois condutores", a=sob(f, f.dur * 0.54))
    else:
        raise KeyError(f.ref)


def entrada_modo(f):
    p = f.empty("DIAGRAMA   /   XL1")
    k = f.parte
    t = f.gtime
    a = f.a
    c = ORANGE
    alt = smooth((t - (CAPS[3][8]["inicio"] - f.item["a"]) / FPS + 0.3) / 0.72)
    p.cap("DUAS BOBINAS   /   UM NÚCLEO", 105, 195, 970, c, f.b)
    p.txt("Corrente de carga" if k == 0 else "Ruído de modo comum", 102, 300, 76, WHITE, a, 800)
    # A corrente no enrolamento inferior troca o sentido entre os exemplos.
    for i, y in enumerate([452, 734]):
        cor = ORANGE if i == 0 else pg(AQUA, GOLD, alt)
        d = 1 if not i else alt * 2 - 1
        arr = indutor(437, y, 586, 8, 0, 1 if not i else -1)
        coords = [(167, y), *arr, (1287, y)]
        p.fluxo(
            coords,
            t if i == 0 else t - (1 - alt) * 2 * (t - (CAPS[3][8]["inicio"] - f.item["a"]) / FPS),
            cor,
            f.b * (0.46 + 0.54 * abs(d)),
            5.5,
            104,
            176,
        )
        p.dot(403, y - 28, 8, WHITE, f.b)
        for xx in [298, 1165]:
            p.arrow(xx, y, 0 if d > 0 else pi, WHITE, f.b * abs(d), 17)
        p.txt("A" if not i else "B", 114, y + 12, 32, WHITE, f.b, "mono")
    for y in [487, 699]:
        p.line(423, y, 1038, y, SOFT, 4, 0.76 * f.b)
    for i, (y, d, c) in enumerate([(552, 1.0, ORANGE), (633, alt * 2 - 1, pg(AQUA, GOLD, alt))]):
        l = 260 + 42 * sin(3.56 * t)
        x = 730 - l * d * 0.5
        p.halo(730, y, 212, c, f.b * 0.12)
        p.line(x, y, x + l * d, y, c, 10, f.b * abs(d))
        p.arrow(x + l * d, y, 0 if d > 0 else pi, c, f.b * abs(d), 17)
    x = 1593
    y = 577
    p.dot(x, y, 142, SOFT, 0.29, 2)
    p.dot(x, y, 109, SOFT, 0.21, 1)
    p.halo(x, y, 208, GOLD, 0.11 + 0.23 * alt)
    if k == 0:
        p.txt("≈ 0", x, y + 24, 80, AQUA, a, 800, "c")
        p.txt("Fluxo resultante", x, 785, 32, GRAY, a, 600, "c")
    else:
        r = sin(4 * t) * 17
        p.line(x - 78, y, x + 74 + r, y, GOLD, 12, a)
        p.arrow(x + 74 + r, y, 0, GOLD, a, 23)
        p.txt("Os fluxos se somam" if k == 1 else "Maior impedância", x, 785, 32, GOLD, a, 700, "c")
        for i in range(4):
            s = (t * 0.5 + i / 4) % 1.0
            p.dot(x, y, 103 + s * 98, GOLD, 0.61 * (1 - s) * a, 2.3)
    p.txt("Fluxo no núcleo", 730, 846, 26, GRAY, f.b, 600, "c")


def cap3(f):
    g = f.g
    n = f.num
    k = f.cena
    t = f.t
    a = f.a
    q = f.q
    if k == "entrada":
        g.cam((44, -4.13, 7.6), 73 - 21 * q, 13 - 35 * q, 66 - 14 * q, 0.53, 0.48, 0, 55, 0.16)
        f.shine("J1", WHITE, 0.27, 0.46)
        p = f.paint()
        f.path(
            [
                (74.3, 12.2, 9.46),
                (69.7, 12.2, 9.24),
                (60.7, 5.95, 7.18),
                (54.7, -0.08, 7.15),
                (48.7, -1.85, 6.6),
                (42, -1.85, 6.4),
            ],
            ORANGE,
            p=smooth((f.dt - 0.9) / 2.3),
            a=a * 0.86,
        )
        f.label((47.3, -1.9, 6.6), "Fio preto", 1640, 326, ORANGE, a=f.e)
        f.label("J1", "J1", 187, 699, WHITE, "Entrada de rede")
    elif k == "fusivel":
        if n == 2:
            f.cam((20.4, 2.4, -1.57), 41, 9, -68, 0.67, 0.46, turn=-13, focus=0.28, alone=True)
            p = f.paint("MODELO 3D   +   MICROGRAFIA M10")
            f.path(
                ["J1.1", (70.76, 38.95), (68.25, 36.44), "XF1.1"], ORANGE, p=ease(f.dt / 2.0), a=a, z=-1.76
            )
            f.label("XF1.1", "XF1", 1707, 705, ORANGE, "Fusível", a=sob(f, 0.71))
            p.campo(89, 175, 655, 656, a, ORANGE)
            p.c.save()
            p.c.clipRRect(sk.RRect.MakeRectXY(RECT(114, 201, 603, 398), 14, 14), doAntiAlias=True)
            girada(p, "M10", 78, 58, 718, 642, 0.51, 0.5, 1.0, 127, k=a)
            p.c.restore()
            p.txt("T 2A 250V", 135, 695, 58, WHITE, a, 800)
            p.txt("T   /   Ação temporizada", 138, 764, 32, ORANGE, f.e, 700)
        else:
            f.cam("XF1", 56, 155, 61, 0.678, 0.426, turn=19, zoom=0.67, tilt=14, focus=0.28, alone=True)
            f.shine("XF1", ORANGE, 0.82, 0.41)
            p = f.paint("MODELO 3D   /   PULSO ILUSTRATIVO")
            f.txt("Ao ligar", "Corrente\nde partida", "Recarga dos capacitores", sz=72, y=201, w=603)
            v = np.linspace(0, 1, 300)
            xx = 107 + v * 545
            yy = 775 - 176 * (np.exp(-np.maximum(0, v - 0.12) * 4.5) * np.clip((v - 0.07) * 20, 0, 1))
            p.line(107, 776, 652, 776, GRAY, 2, a * 0.51)
            p.trace(list(zip(xx, yy)), ORANGE, 6, a, ease(f.u))
            p.txt("tempo", 651, 820, 23, GRAY, a, 600, "r")
    elif k == "tvs":
        f.cam("MOV1", 51, 168, 43, 0.64, 0.48, turn=34, zoom=0.78, tilt=5, focus=0.23, z=7.8)
        f.shine("MOV1", GOLD, 0.7, 0.46)
        p = f.paint("MODELO 3D   +   FOTOGRAFIA")
        f.screen(11, 96, 159, 585, 675, (0.301, 0.69, 2.1), "FOTO 11   /   TVR 10511…")
        f.label("MOV1", "MOV1", 1740, 696, GOLD, "Entre os dois fios", z=10)
    elif k == "surto":
        g.only("MOV1")
        g.cam(xyz("MOV1", 6.2), 39 - 5 * q, 163 + 48 * q, 15, 0.22, 0.467, 13 - 9 * q, 61, 0.08)
        f.shine("MOV1", GOLD, 0.34, 1.0)
        p = f.paint("ANIMAÇÃO CONCEITUAL   /   SEM ESCALA")
        p.cap("MOV1   /   PROTEÇÃO DE ENTRADA", 819, 213, 950, GOLD, f.b)
        p.txt("Varistor" if n == 5 else "Limitação do pico", 812, 320, 75, WHITE, a, 800)
        b = Grafico(p, 829, 440, 903, 287, (0.0, 1.0), (-0.16, 1.2))
        b.eixo("tempo", "tensão", [], [0], f.b)
        v = np.linspace(0, 1.0, 490)
        val = 0.15 * np.sin(5 * v + 0.33) + 0.21 + np.exp(-np.abs((v - 0.48) / 0.044)) * 0.86
        limite = (
            0.137 * np.sin(5 * v + 0.33)
            + 0.21
            + 0.298 * np.tanh((val - (0.15 * np.sin(5 * v + 0.33) + 0.21)) / 0.298)
        )
        b.plot(v, val, RED, 0.85 * f.b, ease(f.phase * 2.4), 4.7, [11, 7] if n == 6 else None)
        b.plot(v, limite, GOLD, a if n == 6 else 0.0, ease(f.u * 1.7))
        tx = pulso(f.gtime, 3.54, 0.1)
        if tx <= ease(f.phase * 2.4):
            b.dot(tx, np.interp(tx, v, val if n == 5 else limite), RED if n == 5 else GOLD, f.b)
        if n == 6:
            badge(p, "Com o varistor", 1460, 525, GOLD, a)
        else:
            badge(p, "Surto", 1455, 525, RED, a)
    elif k == "xl":
        f.cam("XL1", 61, -32, 39, 0.59, 0.51, turn=37, zoom=0.76, tilt=24, focus=0.16, z=10.1)
        f.shine("XL1", ORANGE, 0.21, 0.38)
        p = f.paint()
        f.label((17.6, -19.58, 17.2), "Bobina A", 184, 273, ORANGE, a=sob(f, 0.42))
        f.label((17.7, -26.1, 17.2), "Bobina B", 1711, 738, AQUA, a=sob(f, 1.64))
        f.chip("XL1", 108, 790, ORANGE)
    elif k == "modo":
        entrada_modo(f)
    elif k == "cinza":
        f.cam((24, -16.5, 9.9), 90, -9, 57, 0.57, 0.46, turn=30, zoom=0.85, tilt=24, focus=0.13)
        f.shine("C23 XC5", AQUA, 0.38, 0.36)
        p = f.paint()
        f.label("C23", "330 nF", 1753, 329, AQUA, "C23   /   Antes das bobinas")
        f.label("XC5", "100 nF", 128, 410, AQUA, "XC5   /   Depois das bobinas")
        f.chip("CLASSE X2   /   ENTRE LINHAS", 109, 797, AQUA)
    elif k == "rotulos":
        microscopio(f, "Os dois lados do filtro", [
            ("M11", 0.545, 0.405, 1.12, 0, "0,33 µF   =   330 nF", "MPX2    /    Bloco maior    /    Passo de 15 mm"),
            ("M12", 0.415, 0.624, 1.25, 10, "0,1 µF   =   100 nF", "X2    /    Bloco menor    /    Passo de 10 mm"),
        ], AQUA)
    elif k == "linha":
        f.cam((8, -22, 13), 56, -29, 47, 0.657, 0.47, turn=41, zoom=0.89, tilt=24, focus=0.14)
        f.shine("XL1", ORANGE, 0.14, 0.44)
        f.shine("XBR1", BLUE, f.s * 0.89, None)
        p = f.paint()
        f.txt("Saída do filtro", "Tensão\nalternada", y=221, sz=83, w=612)
        seno(p, 101, 668, 528, 94, t * 0.47, ORANGE, a, 1.75)
        f.label("XBR1", "XBR1", 1721, 312, BLUE, "Quatro pinos", a=f.e)
    else:
        raise KeyError(f.ref)


def ponte(f):
    p = f.empty("DIAGRAMA   /   CARGA RESISTIVA")
    j = f.parte
    t = f.gtime
    a = f.a
    pa = (1108, 295)
    pb = (1108, 708)
    v = (1366, 502)
    m = (850, 502)
    cen = [pa, v, pb, m]
    positivo = j == 1 or (j == 3 and int(f.dt / 1.44) % 2 == 1)
    if j == 0:
        positivo = True
    c = ORANGE if positivo else BLUE
    s = 1.0 if positivo else -1.0
    p.cap("PONTE RETIFICADORA", 100, 235, 551, ORANGE, f.b)
    p.txt(
        ["Quatro\ndiodos", "Primeiro\nsemiciclo", "Segundo\nsemiciclo", "Uma só\ndireção"][j],
        96,
        365,
        78,
        WHITE,
        a,
        800,
        spacing=1.08,
    )
    p.txt(
        [
            "Dois caminhos possíveis",
            "A está acima de B",
            "B está acima de A",
            "A carga recebe pulsos\nde mesma polaridade",
        ][j],
        100,
        553,
        34,
        GRAY,
        a,
        600,
        maxw=538,
        spacing=1.31,
    )
    u = np.linspace(0.0, 1.0, 121)
    p.line(100, 740, 544, 740, GRAY, 1.4, 0.54 * f.b)
    if j == 0:
        seno(p, 101, 740, 444, 72, t * 0.44, GRAY, a, 1.3)
    else:
        for b in range(2):
            h = -1 if b and j != 3 else 1
            xx = 100 + 222 * (b + u)
            yy = 740 - 71 * h * np.sin(u * pi)
            p.trace(
                list(zip(xx, yy)),
                (ORANGE, BLUE)[b] if j != 3 else AQUA,
                5,
                (1.0 if b != int(positivo) or j == 3 else 0.22) * a,
            )
        xx = (f.dt / 1.44) % 1.0 if j == 3 else (f.dt / 2.57) % 1.0
        px = 100 + 222 * ((0 if positivo else 1) + xx)
        py = 740 - 71 * (1 if j == 3 else s) * sin(xx * pi)
        p.halo(px, py, 42, c, 0.5 * a)
        p.dot(px, py, 8, WHITE, a)
    c0 = pg(SOFT, c, 0.9) if j else GRAY
    k = f.b * smooth((f.gtime - 0.22) / 0.81)
    for pt, top, yy, active in [(pa, "A", 246, positivo), (pb, "B", 666, not positivo)]:
        x, y = pt
        color = GRAY if j == 0 else (ORANGE if active else BLUE)
        p.line(928, y, x, y, color, 5, k)
        p.dot(923, y, 8, color, k)
        p.txt(top + ("" if j == 0 else "   + " if active else "   − "), 932, yy, 31, color, k, 800)
        if j:
            p.fluxo([(928, y), pt], f.t, c0, k, 4, 88, 153, 1, None, not active)
    for l, (r, h) in enumerate([(pa, v), (pb, v), (m, pa), (m, pb)]):
        d = inter(r, h, 0.5)
        theta = atan2(h[1] - r[1], h[0] - r[0])
        ativo = j > 0 and (l in ((0, 3) if positivo else (1, 2)))
        cor = c if ativo else GRAY if j == 0 else SOFT
        am = lev(f, 0.6 + l * 0.375) * (0.38 if j and not ativo else 1.0)
        p.line(*r, *h, cor, 4, am)
        if ativo:
            p.fluxo([r, h], t, cor, am, 4.9, 93, 155)
            p.halo(*d, 72, cor, 0.23 * am)
        diodo(p, *d, theta, 31, cor, am)
    carga = [v, (1661, 502), *resistor(1661, 572, 150, 4, 19), (1661, 812), (728, 812), (728, 502), m]
    p.trace(carga, GRAY, 4, k)
    if j:
        p.fluxo(carga, t, AQUA, k, 4.5, 108, 158)
    for x, y in cen:
        p.dot(x, y, 9, WHITE, k)
    p.txt("+", 1421, 464, 49, AQUA, k, 800)
    p.txt("−", 750, 462, 45, AQUA, k, "bold")
    p.txt("Carga", 1732, 653, 32, WHITE, k, 700, "c")
    if j:
        p.arrow(1661, 758, pi * 0.5, AQUA, k, 16)
    p.txt("XBR1", 1108, 512, 28, GRAY, k, "mono", "c")
    p.txt("Saída retificada", 1661, 385, 30, AQUA, k, 700, "c")


def onda(f):
    p = f.empty("CÁLCULO   /   SENOIDAL IDEAL")
    n = f.cena
    a = f.a
    v = np.linspace(0, 1000 / 30.0, 801)
    y = 127 * np.sqrt(2.0) * np.sin(2 * pi * 60e-3 * v)
    graph = Grafico(p, 780, 241, 989, 489, (0, 1000 / 30.0), (-205, 205))
    graph.eixo(
        "tempo (ms)", "tensão (V)", [0, 8.333, 16.667, 25.0, 33.333], [-180, -90, 0, 90, 180], a, 24, dex=1
    )
    if n == "seno":
        f.txt("Onda completa", "60 Hz", "Frequência da rede", sz=106, y=204, w=501, shade=False)
        c2 = smooth((f.palavra + 0.37) / 0.8)
        vup = np.maximum(y, 0) + np.minimum(y, 0) * (1.0 - 2.0 * c2)
        graph.plot(v, y, BLUE, a, 33.334 * ease(f.u * 2.35), w=3.3, dash=[9, 9])
        graph.plot(v, vup, ORANGE, a, 33.334 * ease(f.u * 2.35))
        p.txt("120 Hz", 104, 623, 96, ORANGE, f.e, 800)
        p.txt("Depois da ponte", 106, 697, 36, GRAY, f.e, 600)
        for j in range(4):
            tt = (0.5 + j) * 1000 / 120
            graph.dot(tt, 179.605, GOLD, sob(f, f.dur * 0.54 + j * 0.28))
    else:
        f.txt("Tensão eficaz", "127 V", "Valor da rede", sz=106, y=194, w=514, shade=False)
        graph.plot(v, y, BLUE, a)
        graph.hor(127, WHITE, a)
        graph.hor(127 * math.sqrt(2), GOLD, f.e)
        127 * math.sqrt(2) * smooth((f.dt - 0.07) / (f.dur * 0.65))
        p.txt("127 × √2", 105, 565, 58, WHITE, sob(f, 0.65), 700)
        p.txt("179,6 V", 105, 680, 85, GOLD, f.e, 800)
        p.txt("Valor de pico", 107, 748, 35, GRAY, f.e, 600)
        for j in [1.0, 5.0]:
            tp = 1000 / 240 * j
            graph.dot(tp, 127 * math.sqrt(2), GOLD, f.e)
        x, y1 = graph.pos(32, 127)
        x, y2 = graph.pos(32, 127 * math.sqrt(2))
        p.line(x, y1, x, y2, GOLD, 3, f.e)
        p.arrow(x, y2, -pi * 0.5, GOLD, f.e)
        graph.dot(4.16667 * smooth(f.u * 1.72), 179.605 * sin(0.5 * pi * smooth(f.u * 1.72)), BLUE, a)


def recarga(f):
    p = f.empty("SIMULAÇÃO   /   NGSPICE")
    s = ler("ac127")
    t = s["t"] * 1e3
    a = f.a
    k = f.b
    d = f.parte
    pos = mix(3.67, 5.50, f.i) if not d else mix(5.50, 12.01, f.i)
    p.cap("REDE DE 127 V    /    30 W", 100, 203, 850, ORANGE, k)
    p.txt("Recarga" if not d else "Sustentação", 96, 308, 73, WHITE, a, 800, maxw=523)
    i = np.interp(pos, t, s["vponte"])
    v = np.interp(pos, t, s["bus"])
    p.txt("TENSÃO NO BARRAMENTO", 103, 437, 25, GRAY, k, "mono")
    p.txt(formatar(v) + " V", 95, 533, 87, GOLD, k, "mono")
    medidor(p, 104, 570, 430, 14, clamp((v - 162) / 17), GOLD, k)
    p.txt("CORRENTE DA PONTE", 103, 691, 25, GRAY, k, "mono")
    p.txt(formatar(max(0, i), 2) + " A", 96, 778, 69, BLUE, k, "mono")
    view = Grafico(p, 754, 221, 1022, 246, (0.0, 16.6666), (162, 180))
    lower = Grafico(p, 754, 596, 1022, 137, (0.0, 16.6666), (0, 2))
    view.eixo("", "barramento (V)", [], [164, 168, 172, 176, 180], k)
    lower.eixo("tempo (ms)", "corrente (A)", [0, 4, 8, 12, 16], [0, 1, 2], k)
    for b, c, h in [(view, GOLD, s["bus"]), (lower, BLUE, s["vponte"])]:
        for left in [3.9, 12.233]:
            b.shade(left, left + 1.66, BLUE, 0.085 * k)
        b.plot(t, h, c, 0.41 * k)
        b.plot(t, h, c, k, pos, 4.4)
        b.marca(pos, WHITE, k)
        b.dot(pos, np.interp(pos, t, h), c, k)


def comparar(f):
    p = f.empty("SIMULAÇÃO   /   NGSPICE")
    a = f.a
    p.cap("127 V   /   60 Hz   /   30 W", 96, 194, 850, ORANGE, a)
    p.txt("Ondulação", 93, 312, 84, WHITE, a, 800)
    p.txt("Pico a pico no barramento", 98, 378, 34, GRAY, a, 600)
    b = Grafico(p, 789, 260, 999, 458, (0, 25), (156, 180))
    b.eixo("tempo (ms)", "tensão (V)", range(0, 26, 5), range(156, 181, 6), a)
    for i, (nome, lab, c, val) in enumerate(
        [("ac68", "68 µF", ORANGE, "18,04 V"), ("ac127", "101 µF", AQUA, "12,22 V")]
    ):
        s = ler(nome)
        k = sob(f, 0.35 + 1.58 * i)
        y = 502 + 142 * i
        b.plot(s["t"] * 1e3, s["bus"], c, k, 25.01 * ease((f.dt - 0.21 - 1.36 * i) / 2.61))
        p.txt(lab, 98, y, 31, c, k, 700)
        p.txt(val, 98, y + 70, 61, WHITE, k, 800)
        medidor(p, 372, y + 36, 220, 12, 0.965 if not i else 0.654, c, k)
    p.txt("32% a menos", 100, 832, 39, AQUA, f.e, 800)


def cap4(f):
    g = f.g
    n = f.num
    k = f.cena
    a = f.a
    q = f.q
    if k == "ponte":
        f.cam((5.1, -23.5, 10.26), 64, -18, 50, 0.65, 0.473, turn=39, zoom=0.74, tilt=33, focus=0.25)
        f.shine("XBR1", ORANGE, 0.53, 0.41)
        p = f.paint("MODELO 3D   +   FILMAGEM")
        f.screen(
            ("54", 4.45 + f.dt * 0.97),
            88,
            185,
            599,
            608,
            (0.524, 0.482, 1.13),
            "IMG_9554   /   PERFIL",
            a=sob(f, 0.32),
        )
        f.label("XBR1", "XBR1", 1788, 339, ORANGE, "Marcação parcial   …406")
    elif k == "ponte_pads":
        f.cam((4.5, -22.8, -1.74), 54, -6, -74, 0.511, 0.46, turn=8, tilt=-8, focus=0.21)
        g.params[:, 4, 1] = 0.58
        p = f.paint("MODELO 3D   /   ATRIBUIÇÕES PROPOSTAS")
        f.path(["XL1.4", (63.51, 56.76), (61.66, 58.61), "XBR1.2"], BLUE, p=ease(f.u * 2.6), z=-1.77)
        f.path(["XL1.3", (63.51, 66.37), (60.83, 63.69), "XBR1.3"], ORANGE, p=ease(f.u * 2.6), z=-1.77)
        f.label("XBR1.3", "CA", 1562, 278, ORANGE)
        f.label("XBR1.2", "CA", 1603, 653, BLUE)
        f.label("XBR1.4", "Negativo", 230, 218, GRAY, a=f.e)
        f.label("XBR1.1", "Positivo", 230, 702, GOLD, a=f.e)
    elif k == "retifica":
        ponte(f)
    elif k in ("seno", "pico"):
        onda(f)
    elif k == "tanque":
        recarga(f)
    elif k == "caps":
        g.only("XC1 XC2")
        g.cam((-4.6, -14.27, 12.45), 81 - 14 * q, 68 + 47 * q, 21 + 6 * q, 0.654, 0.478, 0, 62, 0.05)
        p = f.paint("MODELO 3D   /   ELETROLÍTICOS")
        if n == 11:
            f.screen(13, 100, 164, 576, 633, (0.445, 0.571, 1.29), "FOTO 13   /   68 µF   400 V")
            f.label("XC1", "68 µF", 1712, 235, GOLD, "XC1   /   Foto 13")
            f.label("XC2", "33 µF", 801, 715, ORANGE, "XC2   /   Relato", a=f.e)
        else:
            f.txt("Paralelo proposto", "101 µF", "68 µF   +   33 µF", GOLD, 108, 211, 571)
            for y in [547, 749]:
                p.line(119, y, 552, y, WHITE, 3, a)
            for x in [255, 415]:
                capacitancia(p, x, 648, 202, ORANGE, a, 41)
                for y in [547, 749]:
                    p.dot(x, y, 6, WHITE, a)
            p.txt("+", 107, 521, 38, GOLD, a, 800)
    elif k == "comparar":
        comparar(f)
    elif k == "risco":
        p = real(f, 13, 0.507, 0.57, 1.03, dx=-0.01, inc=0.27, side="r")
        f.txt("Capacitores", "Carga\nresidual", "Risco de choque elétrico", RED, 88, 239, 666, shade=False)
        p.line(104, 543, 635, 543, RED, 2, a)
        p.txt("Demonstração em simulação", 102, 663, 31, GRAY, f.e, 600)
    else:
        raise KeyError(f.ref)
