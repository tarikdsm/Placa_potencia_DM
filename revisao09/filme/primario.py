"""Capítulos 05–08. Comutação, transformador, fase, dispersão e grampo."""

from math import cos, pi, radians, sin

import numpy as np
from arte import GRAY, NAVY, SOFT, WHITE, arco, bezier, ease, formatar, ler
from grafia import (
    BLK,
    INTERNO,
    RESULT,
    TAGS,
    WHT,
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
    microscopio,
    rear,
    resistor,
    sob,
)
from motor import AQUA, BLUE, GOLD, ORANGE, PINK, RED, T1, clamp, mix, smooth, xyz


def mag(f):
    # Tensão positiva do barramento no pino 5. O pino 3 e A são as pontas pontuadas.
    p = f.empty("DIAGRAMA FUNCIONAL   /   FLYBACK")
    # Os cinco quadros da explicação vão da cena "fly" ao fim de "off".
    n = f.num - 1
    a = f.a
    t = f.t
    clic = n == 6
    carrega = n in (7, 8)
    x = f.phase
    if clic:
        x = (f.dt / 3.1) % 1.0
        carrega = x < 0.45
        energia = clamp(x / 0.45) if carrega else clamp((1.0 - x) / 0.55)
        ligado = smooth((0.45 - x) * 21.0) * smooth(x * 22.0)
    else:
        energia = x if carrega else (1.0 - x)
        ligado = smooth(f.gtime / 0.42) if carrega else 1.0 - smooth(f.gtime / 0.45)
    ant = 1 - ligado
    ca = ORANGE
    cb = AQUA
    p.cap("XQ1   /   CONVERSOR ISOLADO", 98, 199, 860, ca if carrega else cb, a)
    p.txt(
        {6: "Flyback", 7: "Chave fechada", 8: "Armazenamento", 9: "Chave aberta", 10: "Transferência"}[n],
        92,
        302,
        74,
        WHITE,
        a,
        800,
        maxw=747,
    )
    if clic:
        p.txt("Uma chave eletrônica\ncontrola os pulsos.", 96, 415, 43, GRAY, a, 700, spacing=1.36)
        p.txt("PRIMÁRIO" if carrega else "SECUNDÁRIO", 103, 652, 28, ca if carrega else cb, a, "mono")
        p.txt("Armazenar" if carrega else "Transferir", 98, 738, 62, WHITE, a, 800)
    else:
        p.txt(
            {
                7: "Corrente no primário",
                8: "Energia no campo",
                9: "Polaridade invertida",
                10: "Corrente na saída",
            }[n],
            98,
            399,
            38,
            GRAY,
            a,
            700,
        )
        dados = ler("fly_nominal")
        tt = dados["t"] * 1e6
        b = Grafico(p, 158, 523, 442, 196, (0, 11.4), (0.0, 1.5 if carrega else 12.5))
        b.eixo(
            "tempo (µs)",
            "corrente (A)",
            [0, 3, 6, 9],
            [0, 0.5, 1, 1.5] if carrega else [0, 4, 8, 12],
            a,
            22,
            1 if carrega else 0,
        )
        # Corrente em Ldisp acompanha o primário durante a subida.
        cur = dados["ldisp" if carrega else "vsec"]
        xx = 5.58 * x + 0.04 if carrega else 5.62 + 5.35 * x
        b.plot(tt, cur, ca if carrega else cb, 0.32 * f.b)
        b.plot(tt, cur, ca if carrega else cb, f.b, xx, 4.6)
        b.marca(xx, WHITE, 0.76 * f.b)
        b.dot(xx, np.interp(xx, tt, cur), ca if carrega else cb, f.b)
        p.txt("Curva simulada   /   127 V", 104, 851, 23, SOFT, a, "mono")
    prim = indutor(1050, 381, 201, 7, pi * 0.5, 1)
    sec = indutor(1226, 381, 201, 4, pi * 0.5, -1)
    r1 = [(769, 355), (1050, 355), *prim, (1050, 614)]
    r2 = [(1050, 725), (1050, 774), (769, 774)]
    r3 = [
        *sec[::-1],
        (1226, 355),
        (1699, 355),
        *resistor(1699, 483, 173, 5, 17),
        (1699, 774),
        (1226, 774),
        (1226, 582),
    ]
    for coords in (r1, r2, r3):
        p.trace(coords, SOFT, 4, 0.76)
    # O capacitor de saída segue alimentando a carga enquanto a chave conduz.
    for x0 in (769, 1486):
        capacitancia(p, x0, 564.5, 419, GRAY, 0.84, 39)
    p.txt("Barramento", 758, 309, 29, ca, 1.0, 700)
    p.txt("Saída de 22 V", 1500, 309, 29, cb, 1.0, 700)
    for x0 in [1127, 1148]:
        p.line(x0, 343, x0, 612, GRAY, 6, 0.8)
    p.txt("T1", 1137, 289, 29, GRAY, 1.0, "mono", "c")
    p.txt("XQ1", 956, 684, 27, ca, 1.0, "mono", "r")
    p.txt("D6", 1354, 843, 27, cb, 1.0, "mono", "c")
    for x0, y in [(1011, 580), (1269, 380)]:
        p.dot(x0, y, 8, WHITE)
    for x0, y, c, l in [(989, 378, ca, "5"), (984, 577, ca, "3"), (1298, 385, cb, "A"), (1298, 586, cb, "B")]:
        p.txt(l, x0, y + 8, 25, c, 1, "mono", "c")
    for i in range(4):
        r = 0.5 + 0.5 * sin(t * 2.56 + i)
        p.trace(
            arco(1137, 482, 75 + 78 * energia + i * 24, 114 + i * 17 + 7 * r),
            GOLD,
            2 + 0.95 * r,
            (0.12 + 0.52 * energia) * (0.63 + 0.37 * r),
        )
    p.halo(1137, 482, 208, GOLD, 0.42 * energia)
    p.txt("Campo", 1137, 198, 26, GRAY, 1.0, 700, "c")
    medidor(p, 999, 223, 276, 9, energia**2, GOLD)
    chave(p, 1050, 614, ligado, ca, pi / 2, 111)
    p.fluxo([*r1, *r2], f.t, ca, ligado**3, 5, 86, 206)
    p.fluxo(r3, f.t, cb, ant**3, 5, 93, 213)
    p.fluxo(
        [
            (1486, 553),
            (1486, 355),
            (1699, 355),
            *resistor(1699, 483, 173, 5, 17),
            (1699, 774),
            (1486, 774),
            (1486, 576),
        ],
        f.t,
        cb,
        (ligado**3) * 0.84,
        3.8,
        98,
        155,
    )
    diodo(p, 1354, 774, pi, 29, cb if ant > 0.5 else SOFT)
    p.txt("Carga", 1736, 581, 30, WHITE, 1.0, 700)
    if not clic:
        badge(
            p,
            "Bloqueado" if carrega else "Conduzindo",
            1369,
            697,
            GRAY if carrega else cb,
            a,
            28,
            centro=True,
        )
        for x0, y, s in [
            (959, 445, "+" if carrega else "−"),
            (959, 542, "−" if carrega else "+"),
            (1325, 447, "−" if carrega else "+"),
            (1325, 543, "+" if carrega else "−"),
        ]:
            p.txt(s, x0, y, 41, ca if x0 < 1100 else cb, a, "bold", "c")


def cap5(f):
    k = f.cena
    n = f.num
    g = f.g
    q = f.q
    a = f.a
    if k == "bus":
        if n == 1:
            f.cam((-12, -8.3, 9), 126, -42, 52, 0.62, 0.48, turn=24, focus=0.1, alone=True)
            f.shine("XC1 XC2", ORANGE, 0.48, 0.28)
            f.shine("XC3 XC4", AQUA, 0.75, None)
            p = f.paint()
            f.label("XC1", "Barramento", 1622, 725, ORANGE, "Tensão contínua alta")
            f.label("XC3", "22 V", 145, 294, AQUA, "Saída isolada", a=f.e)
        else:
            g.only("T1/N1 T1/N3 T1/carretel")
            g.bobinas()
            g.cam(T1, 47 - 5 * f.i, 14 + 74 * f.i, 23, 0.67, 0.447, -9, 64, 0.06)
            p = f.paint("MODELO 3D   /   PRIMÁRIO")
            f.txt("Tensão contínua", "Como levar\na energia?", "O campo precisa variar.", sz=75, y=232, w=726)
            p.line(106, 742, 680, 742, SOFT, 1.6, a * 0.58)
            p.line(106, 634, 680, 634, ORANGE, 4, a, ease(f.u * 1.74))
            p.txt("Tensão constante", 105, 702, 27, GRAY, a, 600)
    elif k == "marca":
        microscopio(f, "XQ1   /   Duas vistas da mesma face", [
            ("M14", 0.716, 0.373, 1.42, -39, "…CI70R600", "Prefixo parcialmente encoberto"),
            ("M13", 0.698, 0.363, 1.43, -62, "…0R600", "Final da inscrição e marca circular"),
        ], ORANGE)
    elif k == "chave":
        if n == 3:
            f.cam((-30, -19.02, 12.1), 48, 18, 39, 0.61, 0.467, turn=-34, tilt=18, focus=0.21)
            f.shine("XQ1", ORANGE, 0.21, 0.49)
            p = f.paint("MODELO 3D   +   FOTOGRAFIA")
            f.label((-30.1, -17.48, 18.96), "Aba metálica", 1733, 260, WHITE)
            f.screen(4, 98, 203, 553, 614, (0.31, 0.422, 1.43), "FOTO 04   /   AO LADO DE T1")
        else:
            g.only("XQ1")
            g.cam(xyz("XQ1", 9.8), 49 - 1.1 * q, -15 + 62 * q, 18 - 6 * q, 0.679, 0.435, 4, 66, 0.09)
            p = f.paint("MODELO 3D   /   IDENTIFICAÇÃO PROPOSTA")
            f.txt(
                "XQ1   /   Candidato da SemiHow",
                "HCI70R600",
                "MOSFET de canal N    /    700 V",
                sz=75,
                y=256,
                w=694,
                shade=False,
            )
            p.txt("TO-262   /   Face marcada", 101, 561, 30, ORANGE, f.e, 700)
            p.txt("Porta     •     Dreno     •     Fonte", 101, 627, 35, WHITE, f.e, 700)
            p.txt("Ordem da ficha técnica", 101, 681, 28, GRAY, f.e, 600)
    elif k == "gota":
        g.cam((-29.99, -19, -2.3), 60 - 22 * q, 9 - 16 * q, -29 - 48 * ease(q), 0.644, 0.475, 0, 69, 0.21)
        g.move("XG1", (0.0, 0.0, -17.2 * (1.0 - smooth(f.u / 0.58))))
        f.shine("XG1", BLUE, 0.49, 0.54)
        p = f.paint("MODELO 3D   +   FOTOGRAFIA")
        f.screen(21, 91, 169, 597, 622, (0.52, 0.42, 1.38), "FOTO 21   /   RESINA AZUL", BLUE, sob(f, 0.4))
        f.label("XG1", "XG1", 1694, 711, BLUE, "Resina", a=f.e)
    elif k in ("fly", "on", "off"):
        mag(f)
    elif k == "ciclo":
        p = f.empty("SIMULAÇÃO   /   NGSPICE")
        f.txt(
            "Parâmetro de ensaio",
            "65 kHz",
            "Período de 15,38 µs",
            ORANGE,
            114,
            232,
            544,
            always=True,
            shade=False,
        )
        p.txt(
            "Frequência real\nnão determinada" if n == 13 else "65 mil ciclos\npor segundo",
            104,
            626,
            42,
            GRAY if n == 13 else ORANGE,
            a,
            700,
        )
        ds = ler("fly_nominal")
        tt = ds["t"] * 1e6
        tx = tt[-1] * f.phase
        for i, (lab, c, signal, y, mx) in enumerate(
            [
                ("Comando da chave", ORANGE, "gate", 229, 1.08),
                ("Corrente magnetizante (A)", GOLD, "lmag", 557, 1.5),
            ]
        ):
            b = Grafico(p, 795, y, 959, 177, (0.0, 46.16), (-0.12, mx))
            b.eixo("tempo (µs)" if i else "", lab, [0, 15.38, 30.77, 46.15], [0, 1], f.b, 23, dex=2)
            b.plot(tt, ds[signal], c, 0.25 * f.b)
            b.plot(tt, ds[signal], c, f.b, tx)
            b.marca(tx, WHITE, f.b)
            b.dot(tx, np.interp(tx, tt, ds[signal]), c, f.b)
    else:
        raise KeyError(f.ref)


def enrolar(f):
    g = f.g
    n = f.num
    labels = [
        ("N1", "Primário   /   1ª seção", 16, ORANGE, 6.416, 3.94, 13.23, "3   a   4", "2 fios de 0,4 mm"),
        ("N2", "Secundário", 4, AQUA, 7.13, 5.56, 12.46, "A   a   B", "2 fios de 0,6 mm"),
        ("N3", "Primário   /   2ª seção", 15, GOLD, 8.331, 3.94, 13.23, "4   a   5", "2 fios de 0,4 mm"),
        ("N4", "Auxiliar", 3, PINK, 8.83, 6.68, 10.64, "2   a   1", "1 fio de 0,3 mm"),
    ]
    j = [5, 6, 7, 10].index(n)
    name, titulo, N, c, raio, z1, z2, ends, dia = labels[j]
    shown = " ".join("T1/" + e[0] for e in labels[: j + 1])
    g.only("T1/carretel " + shown)
    g.bobinas()
    g.cam(
        T1,
        41 - 3 * f.i,
        5 + j * 107 + 53 * f.i,
        [21, 17, 8, 23][j] + 8 * cos(pi * f.u),
        0.677,
        0.46,
        7 - 6 * f.i,
        70,
        0.03,
    )
    v = clamp((f.dt - 0.16) / (f.dur - 0.96))
    u = v * 0.73 + smooth(v) * 0.27
    g.grow("T1/" + name, 0.01 + 0.93 * u)
    f.shine("T1/" + name, c, 0.61, 0.35)
    p = f.paint("RECONSTRUÇÃO   /   SEMITEL   •   P. 3")
    p.cap(name + "   /   " + titulo.upper(), 100, 223, 742, c, f.a)
    p.txt(f"{int(u * N + 1e-6):02d}", 83, 436, 198, WHITE, f.a, "mono")
    p.txt("/ " + str(N), 355, 428, 73, c, f.a, "mono")
    p.txt("espiras", 103, 535, 47, GRAY, f.a, 700)
    medidor(p, 103, 580, 475, 9, u, c, f.a)
    lista(f, [("Terminais", ends, c), ("Condutores", dia, WHITE)], y=700, w=542, dy=76)
    for j0 in range(N):
        xx = 103 + 475 * (j0 + 1) / N
        p.line(xx, 609, xx, 620, c, 2, (1.0 if u * N >= j0 + 0.99 else 0.25) * f.a)
    ang = u * N * 2 * pi + (pi if name == "N2" else 0)
    pos = (T1[0] + raio * sin(ang), T1[1] - raio * cos(ang), mix(z1, z2, u))
    vz = np.subtract(g.eye, pos)
    vis = smooth((sin(ang) * vz[0] - cos(ang) * vz[1]) / 20)
    if v > 0 and v < 1:
        x, y = g.proj(pos)
        p.halo(x, y, 69, c, 0.92 * vis)
        p.dot(x, y, 8, WHITE, 0.91 * vis)


def separar(g, k):
    g.bobinas()
    for tag, delta in [
        ("faixa", 40),
        ("ferrite_superior", 22),
        ("isolamento", 13),
        ("folha", 8),
        ("ferrite_inferior", -16),
        ("base", -21),
    ]:
        u = smooth((k - (0.0 if tag == "faixa" else 0.095 if "ferrite" in tag else 0.23)) / 0.737)
        g.move("T1/" + tag, (0, 0, delta * u))


def cap6(f):
    g = f.g
    n = f.num
    k = f.cena
    a = f.a
    q = f.q
    if k == "nome":
        if n == 1:
            g.cam(xyz("T1", 16.51), 65 - 27 * f.i, -25 + 23 * f.i, 56 + 28 * f.i, 0.55, 0.487, 0, 55, 0.35)
            p = f.paint()
            r = xyz("T1", 16.54)
            pts = g.proj(
                [
                    r + [a1, b1, 0.0]
                    for a1, b1 in [(-7.9, 5.88), (8.4, 5.88), (8.4, -1.91), (-7.9, -1.91), (-7.9, 5.88)]
                ]
            )
            p.trace(pts, NAVY, 11, 0.54 * f.e, smooth((f.palavra + 0.27) / 1.1))
            p.trace(pts, GOLD, 4, f.e, smooth((f.palavra + 0.27) / 1.1))
        else:
            p = f.empty("FOTOGRAFIA   /   03")
            f.screen(
                3, 814, 138, 982, 722, (0.28, 0.603, 1.91 + 0.18 * f.i), "T1   /   INSCRIÇÃO NA FITA", a=1.0
            )
            f.txt("Transformador", "ATQ27\n455", "Semitel   /   Versão I", sz=118, w=599, y=210, shade=False)
            p.txt("Ficha de 6 de janeiro de 2021", 101, 691, 31, GRAY, f.e, 600)
    elif k == "ficha":
        g.only("T1")
        g.cam(T1, 92 - 5 * q, -22 + 26 * q, 30 + 3 * q, 0.66, 0.472, -2, 65, 0.056)
        p = f.paint("MODELO 3D   /   SEMITEL   •   PP. 3–4")
        f.txt("ATQ27-455", "Mesmo passo", "3,5 mm entre posições", sz=68, y=198, w=606, shade=False)
        x = 106
        y = 545
        for i in range(5):
            xx = x + 106 * i
            p.dot(xx, y, 20, GOLD, a if i != 3 else 0.35 * a, 3 if i == 3 else 0)
            p.txt(str(i + 1), xx, y + 69, 26, GOLD if i != 3 else GRAY, a, "mono", "c")
            if i:
                p.line(xx - 79, y, xx - 27, y, GRAY, 2, a)
        p.txt("Pino 4 encurtado", x, 709, 34, GRAY, a, 600)
        f.label(WHT, "Fios A e B", 1778, 197, AQUA, a=f.e)
        f.label(YLW, "Fio C", 1773, 787, GOLD, a=f.e)
    elif k == "interno":
        g.only("T1")
        g.hide(TAGS)
        fx = smooth(f.u / 0.72)
        g.cam(
            (T1[0], T1[1], 8.3 + 9.4 * fx),
            87 + 116 * fx,
            -15 + 49 * q,
            32 - 23 * fx,
            0.662,
            0.457,
            9 - 17 * q,
            66,
            0.027,
        )
        separar(g, f.u)
        p = f.paint("VISTA EXPLODIDA   /   CORES ILUSTRATIVAS")
        f.txt(
            "Construção de T1", "Vista interna", "Afastamento ilustrativo", sz=74, y=221, w=566, shade=False
        )
        lista(
            f,
            [("Primário", "N1  e  N3", ORANGE), ("Secundário", "N2", AQUA), ("Auxiliar", "N4", PINK)],
            y=542,
            w=502,
            dy=72,
            a=f.e,
        )
        if f.u > 0.68:
            f.label((T1[0], T1[1], 16.5 + 40 * smooth(f.u / 0.737)), "Fita", 1775, 215, GOLD, a=sob(f, 4.62))
            f.label(
                (T1[0] + 12.0, T1[1], 9.5 + 22 * smooth((f.u - 0.095) / 0.737)),
                "Ferrite",
                1775,
                421,
                GRAY,
                a=sob(f, 4.8),
            )
    elif k in ("n1", "n2", "n3", "n4"):
        enrolar(f)
    elif k == "pino4":
        g.only("T1/base T1/N1 T1/N3 T1/carretel")
        g.cam((-28.1, -13.0, 1.75), 42 - 4 * q, -16 + 23 * q, 9 + 16 * q, 0.647, 0.44, 0, 67, 0.28)
        p = f.paint("MODELO 3D   +   FOTO 22")
        f.screen(22, 89, 182, 584, 588, (0.389, 0.21, 1.19 + 0.14 * q), "FOTO 22   /   QUATRO SOLDAS")
        for j, pin in enumerate("12345"):
            pt = (-36.76 + j * 3.5, -14.02, 1.54 if j == 3 else -0.45)
            x, y = g.proj(pt)
            c = GOLD if j == 3 else GRAY
            k1 = sob(f, 0.18 + j * 0.13)
            p.line(x, y, x, 735, c, 2, k1)
            p.dot(x, y, 7, c, k1)
            p.dot(x, 779, 27, c, k1, 2)
            p.txt(pin, x, 790, 30, c, k1, "mono", "c")
        f.label((-26.26, -14.02, 2.04), "Emenda", 1745, 343, GOLD, "Pino 4   /   Interno", a=sob(f, 0.85))
    elif k == "soma":
        g.only("T1/N1 T1/N3")
        g.bobinas()
        g.cam(T1, 53 - 8 * q, 8 + 75 * q, 18, 0.671, 0.445, -10, 68, 0.011)
        g.move("T1/N1", (0, 0, -5.76 * (1.0 - q)))
        g.move("T1/N3", (0, 0, 5.76 * (1.0 - q)))
        g.glow("T1/N1", ORANGE, 0.65).glow("T1/N3", GOLD, 0.63)
        p = f.paint("MODELO 3D   /   PRIMÁRIO")
        p.cap("DOIS TRECHOS EM SÉRIE", 103, 234, 602, GOLD, a)
        p.txt("16 + 15", 96, 375, 96, WHITE, a, 800)
        p.line(101, 441, 551, 441, SOFT, 2, a)
        p.txt("31", 86, 634, 181, ORANGE, f.e, 800)
        p.txt("espiras", 370, 628, 52, WHITE, f.e, 700)
    elif k == "ratio":
        if n == 11:
            g.only("T1/N1 T1/N2 T1/N3")
            g.bobinas()
            g.cam(T1, 70 - 6 * f.i, 10 + 44 * f.i, 19, 0.657, 0.454, -3, 78, 0.015)
            g.move("T1/N2", (0.0, 0.0, -6.87))
            g.move("T1/N1 T1/N3", (0.0, 0.0, 6.27))
            p = f.paint("MODELO 3D   /   RELAÇÃO DE ESPIRAS")
            indicador(f, "Primário", "31", 101, 283, ORANGE, sz=115, unidade="espiras")
            indicador(f, "Secundário", "4", 101, 585, AQUA, sz=115, unidade="espiras")
        elif n == 12:
            p = f.empty("RELAÇÃO IDEAL   /   MESMO FLUXO")
            f.txt(
                "Relação de espiras", "7,75   /   1", "31 divididas por 4", sz=94, y=291, w=580, shade=False
            )
            p.cap("TENSÕES INDUZIDAS   /   EXEMPLO", 789, 220, 884, GRAY, a, 25)
            v = np.linspace(0.0, 1.0, 480)
            h = np.sin((v * 1.53 - 0.32 * f.dt) * pi * 2)
            b = Grafico(p, 805, 310, 957, 440, (0, 1), (-1.15, 1.15))
            b.hor(0, GRAY, a)
            for label, h0, c, x0 in [("Primário", h, ORANGE, 827), ("Secundário", h / 7.75, AQUA, 1239)]:
                b.plot(v, h0, c, a)
                p.line(x0, 798, x0 + 52, 798, c, 5, a)
                p.txt(label, x0 + 79, 809, 31, c, a, 700)
                b.dot(v[247], h0[247], c, a)
            b.marca(v[247], GRAY, a)
        else:
            g.cam((-32, 23.5, 10.6), 74 - 13 * f.i, 154 + 24 * f.i, 35 + 27 * f.i, 0.661, 0.447, 0, 68, 0.16)
            f.shine("XC4 XC3", AQUA, 0.29, 0.55)
            p = f.paint()
            f.txt("Valor médio", "22 V", "Depende do ponto de operação", AQUA, 112, 194, 689)
            lista(
                f,
                [("01", "Pulsos", GOLD), ("02", "Carga", GOLD), ("03", "Controle", GOLD)],
                x=104,
                y=573,
                dy=72,
                w=450,
            )
    elif k == "foil":
        g.only("T1/folha")
        g.cam(T1, 55 - 16 * q, -78 + 116 * q, 44 - 19 * q, 0.663, 0.423, 15 - 4 * q, 65, 0.059)
        g.grow("T1/folha", ease(f.u * 1.31))
        p = f.paint("MODELO 3D   /   CAMADA EXTERNA")
        f.txt("Saída C", "Uma faixa\naberta", "Uma única conexão", sz=85, w=574, y=244, shade=False)
        f.label((-24.93, -8.61, 8.85), "Abertura", 1688, 762, GOLD, a=sob(f, 3.11))
    else:
        raise KeyError(f.ref)


def fase(f):
    p = f.empty("DIAGRAMA   /   SEMITEL   •   P. 3")
    p.cap("ATQ27-455   /   PONTOS DE FASE", 101, 187, 1114, AQUA, f.a)
    p.txt("Extremidades em fase", 97, 286, 69, WHITE, f.a, 800)
    for i, (x, lbl, ini, end, c) in enumerate(
        [
            (347, "Primário", "3", "5", ORANGE),
            (958, "Secundário", "A", "B", AQUA),
            (1525, "Auxiliar", "2", "1", PINK),
        ]
    ):
        y = 438
        small = sob(f, 0.14 * i)
        sign = cos((f.dt - 0.44) * pi * 0.67) > 0
        p.txt(lbl, x, 806, 38, c, small, 800, "c")
        path = [
            (x - 106, y),
            *indutor(x, y, 230, 8 if i == 0 else 4 if i == 1 else 3, pi * 0.5),
            (x - 106, y + 230),
        ]
        p.trace(path, c, 14, 0.12 * small)
        p.trace(path, c, 5, small)
        p.txt(ini, x - 132, y + 13, 35, WHITE, small, "mono", "r")
        p.txt(end, x - 132, y + 240, 35, GRAY, small, "mono", "r")
        p.dot(x - 42, y + 38, 11, WHITE, small)
        circle(p, x - 42, y + 38, 25, 0.53 * f.dt, c, small, 3)
        for j, y0 in enumerate([y + 31, y + 230]):
            p.txt(
                "+" if sign != bool(j) else "−",
                x + 146,
                y0,
                49,
                GOLD if sign != bool(j) else BLUE,
                sob(f, 0.98),
                "bold",
                "c",
            )
        if i < 2:
            p.line(x + 292, y - 22, x + 292, y + 265, SOFT, 2, 0.24 * small, dash=[9, 10])


def preto(f):
    n = f.num
    p = f.empty("SIMULAÇÃO   /   NGSPICE   •   127 V")
    d = ler("fly_nominal")
    tt = d["t"] * 1e6
    bk = d["ret-sw"]
    wh = d["bruto"]
    a = f.a
    k = f.b
    completo = n == 12
    if completo:
        b = Grafico(p, 228, 316, 1518, 400, (0.0, 30.77), (-8.0, 76.0))
        p.txt("A tensão do fio preto muda a cada ciclo", 98, 217, 59, WHITE, a, 800, maxw=1692)
        b.eixo(
            "tempo (µs)", "tensão em relação a SEC (V)", [0, 5, 10, 15, 20, 25, 30], [0, 20, 40, 60], a, 25
        )
        for left in (0, 15.38):
            b.shade(left, left + 5.62, ORANGE, 0.086 * k)
            b.shade(left + 5.8, left + 10.92, AQUA, 0.078 * k)
        x = 30.77 * f.u
        b.plot(tt, wh, WHITE, a, w=3.7)
        b.plot(tt, bk, AQUA, 0.53 * a, w=3.75)
        b.plot(tt, bk, AQUA, a, x, 4.8)
        b.marca(x, GRAY, a)
        b.dot(x, np.interp(x, tt, bk), AQUA, a)
        for x0, lab, c in [(243, "Fio branco   /   A", WHITE), (733, "Fio preto   /   B", AQUA)]:
            p.line(x0, 827, x0 + 55, 827, c, 6, a)
            p.txt(lab, x0 + 80, 837, 30, c, a, 700)
    else:
        ativo = n == 10
        s = RESULT["chaveamento"]["nominal"]
        v = s["Vpreto_ligada_V" if ativo else "Vpreto_transferencia_V"]
        c = GOLD if ativo else AQUA
        b = Grafico(p, 803, 268, 928, 441, (0.0, 15.39), (-8.0, 76.0))
        p.cap("T1_BLACK   /   PONTA B", 103, 217, 581, c, a)
        p.txt("Chave ligada" if ativo else "Transferência", 96, 318, 72, WHITE, a, 800, maxw=598)
        p.txt(("+" if v > 0 else "−") + formatar(abs(v), 2) + " V", 90, 498, 91, c, a, 800, maxw=592)
        p.txt("Mediana no intervalo", 99, 564, 32, GRAY, a, 600)
        p.line(100, 641, 579, 641, c, 2, a)
        p.txt("D6 bloqueado" if ativo else "D6 conduzindo", 101, 723, 41, WHITE, a, 700)
        b.eixo("tempo (µs)", "tensão de B em relação a SEC (V)", [0, 3, 6, 9, 12, 15], [0, 20, 40, 60], a)
        inicio, fim = (0.09, 5.63) if ativo else (5.82, 10.75)
        b.shade(inicio, fim, c, 0.105 * a)
        b.plot(tt, bk, SOFT, 0.74 * a, w=3.1)
        sel = (tt >= inicio) & (tt <= fim)
        b.plot(tt[sel], bk[sel], c, a, w=5.2)
        tx = mix(inicio, fim, f.i)
        b.marca(tx, WHITE, a)
        b.dot(tx, np.interp(tx, tt, bk), c, a)
        p.txt("SEC   /   Retorno do secundário", 100, 812, 26, GRAY, a, 600)


def cap7(f):
    n = f.num
    g = f.g
    k = f.cena
    t = f.t
    a = f.a
    if k == "folha":
        if n == 1:
            g.only("T1/folha")
            g.cam(T1, 43 - 5 * f.i, 24 + 51 * f.i, 17 - 12 * f.i, 0.603, 0.402, 0, 67, 0.09)
            f.shine("T1/folha", ORANGE, 0.31, 1.0)
            p = f.paint("MODELO 3D   /   SEMITEL   •   P. 3")
            f.txt("Material", "Cobre", "Faixa aberta", ORANGE, 93, 251, 512, shade=False)
            # Extensão entre as bordas de 5,7 e 11,7 mm da folha modelada.
            theta = radians(24 + 51 * f.i)
            pt = [T1[0] + 9.35 * cos(theta), T1[1] + 9.35 * sin(theta)]
            (x0, y0), (x1, y1) = g.proj([[*pt, z] for z in [5.7, 11.7]])
            x = 1710
            for xx, yy in [(x0, y0), (x1, y1)]:
                p.line(xx, yy, x + 22, yy, GOLD, 2.7, f.e)
            p.line(x, y0 - 9, x, y1 + 9, GOLD, 3, f.e)
            for yy, ang in [(y0 - 9, pi / 2), (y1 + 9, -pi / 2)]:
                p.arrow(x, yy, ang, GOLD, f.e, 9)
            badge(p, "6 mm", x, (y0 + y1) / 2 + 12, GOLD, f.e, 37, centro=True)
        else:
            g.only(INTERNO + " T1/folha T1/T1_YELLOW")
            g.bobinas()
            g.cam(T1, 53 - 8 * f.i, -26 + 36 * f.i, 21 + 6 * f.i, 0.61, 0.442, 0, 63, 0.07)
            g.grow("T1/folha", 0.57 + f.i * 0.42)
            f.shine("T1/folha T1/T1_YELLOW", GOLD, 0.42, 0.63)
            p = f.paint("ANIMAÇÃO   /   FUNÇÃO PROVÁVEL")
            f.txt("Ruído elétrico", "Blindagem", "Acoplamento capacitivo", GOLD, 73, 226, 632)
            for j in range(6):
                y = 470 + j * 35
                l = bezier((591, y), (832, y + 75), (890, y - 164), (1154, y - 83 + 20 * sin(t * 3 + j)))
                p.fluxo(l, f.t, AQUA, a * 0.64, 2.7, 168, 184, dash=[8, 12])
            fio(f, "YELLOW", GOLD, a=a)
    elif k == "fioC":
        if n == 3:
            g.cam((-20.82, -15.6, 4.85), 42 - 8 * f.i, 31 - 24 * f.i, 35 + 8 * f.i, 0.672, 0.445, 0, 57, 0.19)
            f.shine("T1/T1_YELLOW", GOLD, 0.93, 0.37)
            p = f.paint("MODELO 3D   +   FOTOGRAFIA")
            f.screen(4, 96, 182, 577, 653, (0.419, 0.473, 1.44 + 0.21 * f.i), "FOTO 04   /   FIO DOURADO")
            f.label((-22.76, -14.0, 1.72), "Pino 5", 792, 727, GOLD, side="l")
            f.label(YLW, "Saída C", 1773, 369, GOLD, a=f.e)
        elif n == 4:
            # Trecho da solda 24 ao negativo de XC2, sobre a própria fotografia.
            p, xy, s = rear(f, "b07", 36.9, 58.8, 42, 0.511, 0.414, 0.91, pan=(1.1, 1.0), shade=0.13)
            p.callout(xy("T1.C"), "T1_YELLOW", 102, 595, a, GOLD, "S24   /   Dourado", "l", f.t)
            d = xy("XC2.2")
            p.fluxo(
                [xy("T1.C"), xy((37.04, 57.36)), d], t, GOLD, a, 4.6, 103, 151, smooth((f.u - 0.22) / 0.46)
            )
            p.callout(d, "XC2", 1764, 246, f.e, ORANGE, "Retorno do primário", "r", t)
            f.chip("Cobre aparente", 111, 196, GOLD)
        else:
            g.only("T1/folha T1/T1_YELLOW T1/base")
            g.cam((-27, -6, 5.7), 65 - 4 * f.i, -37 + 61 * f.i, 26 + 18 * f.i, 0.645, 0.442, -5, 61, 0.15)
            f.shine("T1/folha T1/T1_YELLOW", GOLD, 0.37, 0.41)
            p = f.paint("RECONSTRUÇÃO   /   HIPÓTESE")
            f.txt(
                "Fio dourado   /   C",
                "Blindagem",
                "Provável conexão ao\nretorno do primário",
                GOLD,
                73,
                213,
                564,
                shade=False,
            )
            fio(f, "YELLOW", GOLD, a=a)
            f.label(YLW, "T1_YELLOW", 1752, 744, GOLD, a=sob(f, 1.18))
    elif k == "fioAB":
        if n == 6:
            g.only("T1/N2 T1/T1_WHITE T1/T1_BLACK T1/carretel")
            g.cam((-28, 8.0, 11.3), 61 - 8 * f.i, 128 + 64 * f.i, 18 + 12 * f.i, 0.651, 0.45, 7, 64, 0.05)
            f.shine("T1/N2", AQUA, 0.64, 0.51)
            g.glow("T1/T1_WHITE", WHITE, 0.17).glow("T1/T1_BLACK", BLUE, 0.064)
            p = f.paint("MODELO 3D   /   SECUNDÁRIO")
            f.txt(
                "Fios de cima",
                "A   e   B",
                "Um enrolamento,\nduas extremidades.",
                sz=96,
                w=564,
                y=247,
                shade=False,
            )
            f.chip("N2   /   4 espiras", 103, 688, AQUA, f.e)
        else:
            g.cam((-26.2, 16.5, 11.4), 48 - 2 * f.i, 175 - 18 * f.i, 52 + 8 * f.i, 0.506, 0.45, 0, 56, 0.16)
            f.shine("T1/T1_WHITE T1/T1_BLACK", WHITE, 0.062, 0.36)
            p = f.paint()
            fio(f, "WHITE", WHITE, ease(f.u * 2), a * 0.48)
            fio(f, "BLACK", BLUE, ease(f.palavra * 0.76), f.e * 0.9)
            f.label(WHT, "A   /   Branco", 1737, 713, WHITE, "T1_WHITE")
            f.label(BLK, "B   /   Preto", 144, 321, BLUE, "T1_BLACK", a=f.e)
    elif k == "fase":
        fase(f)
    elif k == "preto" and n == 9:
        f.cam(
            (-25.0, 15.0, -2.1),
            49,
            12,
            -77,
            0.515,
            0.445,
            turn=-14,
            zoom=0.82,
            tilt=-7,
            focus=0.15,
            alone=True,
        )
        f.shine("D6", AQUA, 0.47, 0.43)
        p = f.paint("MODELO 3D   /   CIRCUITO PROPOSTO")
        f.path(
            ["T1.A", (18.25, 16.92), (21.26, 13.91), (22.46, 12.71), (22.46, 10.42)],
            WHITE,
            p=ease(f.dt / 2),
            z=-1.93,
            a=a,
            dash=[12, 13],
        )
        f.path(
            ["T1.B", (29.85, 21.7), (27.25, 24.3), "D6.3"],
            AQUA,
            p=ease(f.palavra * 0.71),
            z=-1.93,
            a=f.e,
            rev=True,
        )
        f.label("T1.A", "A   /   Branco", 123, 591, WHITE, "Positivo da saída")
        f.label("D6", "D6", 1795, 262, AQUA, "Diodo no retorno", a=f.e)
        f.label("T1.B", "B   /   Preto", 1795, 721, BLUE, a=f.e)
    elif k in ("preto", "duas"):
        preto(f)
    else:
        raise KeyError(f.ref)


def linhas_de_campo(f):
    g = f.g
    n = f.num
    t = f.t
    a = f.a
    g.only("T1/N1 T1/N2")
    g.bobinas()
    g.cam(T1, 61 - 7 * f.q, -32 + 78 * f.q, 22 - 13 * f.q, 0.658, 0.45, -14, 60, 0.028)
    g.glow("T1/N2", AQUA, 0.54).glow("T1/N1", ORANGE, 0.22)
    p = f.paint("ANIMAÇÃO CONCEITUAL   /   FLUXO MAGNÉTICO")
    f.txt(
        "Primário e secundário",
        "Acoplamento" if n == 1 else "Fluxo disperso",
        "Uma parte do fluxo é comum." if n == 1 else "Uma parte fecha outro caminho.",
        ORANGE,
        67,
        240,
        674,
        shade=False,
    )
    p.line(105, 592, 167, 592, AQUA, 4, f.b)
    p.txt("Fluxo compartilhado", 195, 603, 31, GRAY, f.b, 600)
    if n == 2:
        p.line(105, 671, 167, 671, ORANGE, 4, a, dash=[9, 7])
        p.txt("Fluxo de dispersão", 195, 682, 31, GRAY, a, 600)
    # As curvas são diagramas vetoriais no espaço do modelo, não resultados FEM.
    v = np.linspace(0, 2 * pi, 145)
    for i in range(5):
        theta = i * pi * 0.38 - 0.34
        rho = 6.41 * (1.0 + np.cos(v))
        z = 8.4 + 9.5 * np.sin(v)
        coords = g.proj(np.column_stack([T1[0] + rho * cos(theta), T1[1] + rho * sin(theta), z]))
        p.fluxo(coords, t, AQUA, lev(f, 0.35 * i) * (0.43 if n == 2 else 0.75), 2.65, 111, 118)
    if n == 2:
        for j in range(4):
            theta = radians(-139.0 + 34 * j + 56 * f.q)
            rho = 3.33 * (1.0 + np.cos(v))
            coords = g.proj(
                np.column_stack([T1[0] + rho * cos(theta), T1[1] + rho * sin(theta), 9.0 + 7.74 * np.sin(v)])
            )
            p.fluxo(coords, t, ORANGE, 0.84 * sob(f, 0.14 * j), 3.4, 136, 168, dash=[12, 9])


def dados_dispersao(f):
    p = f.empty("FICHA DE REFERÊNCIA   /   SEMITEL   •   P. 7")
    a = f.a
    n = f.num
    valores = np.array([3.31, 3.35, 3.34, 3.35, 3.36])
    p.cap("ATQ27-455   /   100 kHz", 99, 215, 637, ORANGE, f.b)
    if n == 7:
        p.txt("Dispersão", 95, 332, 81, WHITE, a, 800)
        p.txt("Cinco transformadores da ficha", 98, 409, 32, GRAY, a, 600)
        indicador(f, "Média informada", "3,34", 98, 588, ORANGE, f.e, unidade="µH", sz=101)
        b = Grafico(p, 849, 254, 850, 448, (0.5, 5.5), (3.29, 3.38))
        b.eixo(
            "amostra", "indutância de dispersão (µH)", range(1, 6), [3.30, 3.32, 3.34, 3.36, 3.38], a, 25, 2
        )
        for i, v in enumerate(valores):
            x, y = b.pos(i + 1.0, v)
            k = sob(f, 0.52 + 0.44 * i)
            p.line(x, 701, x, y, ORANGE, 4, 0.84 * k, k)
            b.dot(i + 1, v, ORANGE, k, 11)
            p.txt(formatar(v, 2), x, y - 31, 26, WHITE, k, "mono", "c")
        b.hor(3.34, GOLD, f.e)
    else:
        p.txt("Limite da especificação", 98, 332, 80, WHITE, a, 800)
        for i, (lab, c, v) in enumerate([("Média", GOLD, 3.34), ("Limite", RED, 25)]):
            yy = 507 + 177 * i
            am = lev(f, 0) if not i else sob(f, 0.41)
            p.txt(lab, 100, yy, 36, GRAY, am, 700)
            p.txt(formatar(v, 2 if not i else 0) + " µH", 1458, yy + 5, 54, c, am, 800)
            medidor(p, 335, yy - 23, 1032, 25, v / 25 * ease((f.dt - 0.42) / 2.4) if i else v / 25, c, am)
        p.txt("O exemplar fotografado não foi medido.", 102, 827, 30, GRAY, a, 600)


def pico(f):
    p = f.empty("SIMULAÇÃO   /   127 V   •   NGSPICE")
    a = f.a
    n = f.num
    dois = n != 3
    d = RESULT["chaveamento"]
    base = ler("pico_nominal")
    b = Grafico(p, 785, 246, 980, 474, (-0.4, 1.6), (-16, 715 if dois else 500))
    b.eixo(
        "tempo após abertura (µs)",
        "tensão de dreno em relação a HOT (V)",
        [-0.4, 0, 0.4, 0.8, 1.2, 1.6],
        [0, 150, 300, 450, 600] if dois else [0, 100, 200, 300, 400, 500],
        f.b,
        24,
        0,
        1,
    )
    b.marca(0, WHITE, 0.83 * f.b)
    if not dois:
        f.txt(
            "T1   /   Dispersão",
            "Um pico\nde tensão",
            "A chave acaba de abrir.",
            ORANGE,
            81,
            246,
            568,
            shade=False,
        )
        tx = -0.4 + 2 * ease(f.u * 1.1)
        x = base["apos_abertura_us"]
        b.plot(x, base["dreno"], ORANGE, 0.24 * f.b)
        b.plot(x, base["dreno"], ORANGE, f.b, tx)
        b.dot(tx, np.interp(tx, x, base["dreno"]), ORANGE, a)
        j = np.argmax(base["dreno"])
        b.dot(x[j], base["dreno"][j], RED, f.e)
        badge(p, "Abertura", 102, 743, GOLD, a, 29)
        f.tela.txt("0 µs", 302, 746, 36, GRAY, a, 700)
        return
    p.cap("DISPERSÃO   /   127 V", 95, 199, 602, ORANGE, f.b)
    p.txt("Pico no dreno", 93, 305, 70, WHITE, f.b, 800)
    for i, (key, c, L) in enumerate([("nominal", GOLD, "3,34 µH"), ("limite", RED, "25 µH")]):
        dados = ler("pico_" + key)
        y0 = 439 + 178 * i
        alpha = lev(f, 0.15 + 2.42 * i)
        xpos = dados["apos_abertura_us"]
        yy = dados["dreno"]
        ix = np.argmax(yy)
        fim = -0.4 + 2.1 * ease((f.gtime - 0.2 - i * 2.17) / 4.16)
        b.plot(xpos, yy, c, alpha, fim, 4.1)
        b.dot(xpos[ix], yy[ix], c, alpha * smooth((fim - xpos[ix]) / 0.22))
        p.line(100, y0 - 9, 172, y0 - 9, c, 5, alpha)
        p.txt(L, 206, y0, 32, c, alpha, 700)
        if n == 9:
            p.txt("Média da ficha" if not i else "Limite da ficha", 98, y0 + 74, 40, WHITE, alpha, 700)
        else:
            valor = d[key]["dreno"]["max"]
            p.txt(formatar(valor, 1) + " V", 96, y0 + 81, 70, WHITE, sob(f, 0.27 + i * 0.81), 800)
    p.txt("Picos entre 6 e 8 ms", 101, 822, 25, GRAY, f.b, "mono")


def cap8(f):
    n = f.num
    k = f.cena
    g = f.g
    q = f.q
    a = f.a
    t = f.t
    if k == "fluxo":
        linhas_de_campo(f)
    elif k == "dispersao":
        pico(f)
    elif k == "clamp":
        g.cam((-24.2, -8.26, -2.6), 43 - 9 * q, -15 + 28 * q, -73 + 14 * q, 0.559, 0.442, 0, 62, 0.25)
        f.shine("D10 C2 R37 R38", ORANGE, 0.28, 0.43)
        if n == 6:
            g.glow("R37 R38", RED, 0.6 + 0.23 * sin(f.dt * 4.0))
        p = f.paint("MODELO 3D   /   GRAMPO RCD PROPOSTO")
        if n == 4:
            for j, (ref, lbl, x, y, c) in enumerate(
                [
                    ("D10", "Diodo", 141, 455, ORANGE),
                    ("C2", "Capacitor", 590, 211, AQUA),
                    ("R37", "R37", 1662, 301, GOLD),
                    ("R38", "R38", 1701, 623, GOLD),
                ]
            ):
                f.label(ref, lbl, x, y, c, ("261 kΩ" if j > 1 else ref), a=sob(f, 0.24 + 0.62 * j))
        if n == 5:
            f.path(
                ["T1.3", "D10.1", "D10.2", (22.17, 42.06), (23.98, 42.06), "C2.2"],
                ORANGE,
                w=5,
                space=85,
                p=ease(f.u * 1.4),
                a=a,
                z=-2.55,
            )
            f.label("D10", "D10", 156, 305, ORANGE, "Condução")
            f.label("C2", "C2", 1657, 786, AQUA, "Armazenamento", a=f.e)
        if n == 6:
            for i, ref in enumerate(["R37", "R38"]):
                x, y = g.point(ref)
                p.halo(x, y, 144, RED, (0.27 + 0.11 * sin(4 * f.dt + i)) * a)
                for j in range(4):
                    u = (t * 0.53 + j / 4) % 1.0
                    p.dot(x, y, 48 + 83 * u, RED, (1.0 - u) ** 2 * a * 0.67, 2.45)
            f.txt("R37   /   R38", "Dissipação", "Dois resistores de 261 kΩ", RED, 72, 266, 549)
            f.chip("0,50 W   /   Ensaio nominal", 103, 598, RED, f.e)
    elif k == "faixa":
        dados_dispersao(f)
    elif k == "stress" and n < 11:
        pico(f)
    elif k == "stress":
        g.only("XQ1 T1 XC6 XC2 PCI")
        g.cam((-29.9, -19.1, 10.2), 54 - 10 * f.i, 21 - 38 * f.i, 36 - 3 * f.i, 0.73, 0.488, 0, 63, 0.23)
        f.shine("XQ1", RED, 0.78, 0.27)
        p = f.paint("MODELO 3D   +   SIMULAÇÃO")
        f.txt(
            "127 V   /   Dois cenários",
            "Efeito na chave",
            "Picos com dois modelos da chave",
            RED,
            76,
            201,
            739,
        )
        for j, (u, v, w) in enumerate(
            [
                ("Dispersão", "3,34 µH", "25 µH"),
                ("Saída 1", "21,960 V", "21,961 V"),
                ("Saída 2", "53,968 V", "53,968 V"),
                ("Coss fixa", "436 V", "656 V"),
                ("Coss variável", "430 V", "695 V"),
            ]
        ):
            y = 492 + 76 * j
            k1 = sob(f, 0.18 + j * 0.32)
            for xx, txt, c in [
                (104, u, GRAY),
                (399, v, GOLD if j == 0 else WHITE),
                (694, w, RED if j in (0, 3, 4) else WHITE),
            ]:
                p.txt(txt, xx, y, 33, c, k1, 800 if j in (0, 3, 4) else 600)
            p.line(103, y + 22, 860, y + 22, GRAY, 1, 0.33 * k1)
    else:
        raise KeyError(f.ref)
