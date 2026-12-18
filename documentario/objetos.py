"""Cenas complementares em milímetros. Nada aqui muda o CAD da placa.

Os modelos da carcaça e da câmera são representações externas esquemáticas.
Os cortes da via, da montagem SMD e do optoacoplador têm escala própria.
"""

from math import cos, pi, sin

import numpy as np
from malhas import Book, geometry
from motor import MAT, color, pack
from shapely.geometry import Point, box
from shapely.ops import unary_union

EXTRAS = "UDR CAM VIA SMT OPTO CABO"


def produto(m):
    # Dimensões externas do UDR. Detalhes esquemáticos para dar contexto.
    m.obj("UDR", "casco")
    m.turn(
        [
            (38, 0),
            (43, 1),
            (46, 3),
            (48, 6),
            (49, 9),
            (49.7, 16),
            (52.6, 55),
            (54.7, 106),
            (55, 127),
            (54.83, 148),
            (54.0, 165),
            (52.6, 173),
            (51.9, 174.2),
            (51.4, 174.6),
        ],
        "plastico",
        n=160,
    )
    m.cyl(43.3, 1.6, "borracha", b=-1, n=96)
    m.obj("UDR", "aro")
    m.turn([(51.5, 174.5), (51.8, 175), (51.6, 176.1), (51.1, 176.6)], "azul", n=160)
    m.obj("UDR", "topo")
    m.turn(
        [
            (51.1, 176.4),
            (51.6, 176.65),
            (50.9, 178.7),
            (49, 180.4),
            (46.4, 181.3),
            (43, 182.1),
            (34, 183.17),
            (17, 183.84),
            (0.5, 184.1),
        ],
        "plastico",
        n=160,
    )
    m.obj("UDR", "tela")
    m.box(25, 3.4, 13.8, "grafite", 0, -54.3, 97.8, 1.3, bevel=0.9, n=8)
    m.box(23.3, 0.5, 12.2, "preto", 0, -56.06, 98.6, 0.2, bevel=0.2)
    for i, v in enumerate(
        (1.9, 3.2, 2.1, 4.7, 5.4, 3.6, 2.9, 3.4, 7.1, 5.3, 2.7, 3.1, 4.3, 4.9, 5.3, 3.7)
    ):
        m.box(0.74, 0.3, v, "N2", -9 + i * 1.2, -56.45, 100.9, 0.09)
    m.obj("UDR", "ventilacao")
    for j in range(3):
        for i in range(120):
            a = (i + 0.5 * (j % 2)) * pi / 60
            r = 48.72 + 0.46 * j
            m.cyl(
                0.58,
                0.45,
                "bobina",
                r * sin(a),
                -r * cos(a),
                7.9 + j * 1.65,
                ang=(90, 0, a * 180 / pi),
                n=7,
                bevel=0,
            )
    # Cinco conectores RJ45 estilizados. As portas LAN 3 e 4 representam PoE.
    m.obj("UDR", "traseira")
    m.box(24.3, 8, 117, "cinza", 0, 51.6, 17, 1.75, bevel=1.7)
    m.box(22, 1.35, 113, "papel", 0, 55.7, 19, 0.54, bevel=0.34)
    m.box(14.3, 0.74, 1.98, "grafite", 0, 56.41, 125, 0.26)
    for i in range(5):
        m.obj("UDR", "rj" + str(i))
        z = 113 - 17 * i
        m.box(17.5, 2.1, 14.6, "aco", 0, 56.3, z - 7.3, 0.62, bevel=0.32)
        m.box(15.3, 0.92, 10.6, "grafite", 0, 57.23, z - 5, 0.21)
        m.box(7, 0.97, 3.8, "preto", 0, 57.26, z - 6.4, 0.16)
        for j in range(8):
            m.box(
                0.57, 0.4, 3.3, "ouro", -4.9 + 1.4 * j, 57.83, z + 1.2, 0.11, bevel=0.1
            )
        for x in [-7.2, 7.2]:
            m.box(
                2,
                0.27,
                1.2,
                ("N2" if i in (2, 3) else "borracha"),
                x,
                57.56,
                z - 6.24,
                0.1,
            )
    m.obj("UDR", "rede")
    m.box(15.4, 1.7, 9.4, "preto", 0, 56.05, 25, 0.61)
    for x in (-3.7, 3.7):
        m.cyl(0.94, 0.5, "estanho", x, 56.75, 29.7, ang=(-90, 0, 0), n=18)
    # Câmera de rede genérica, com lente e anel de iluminadores.
    m.obj("CAM", "corpo")
    rx = (90, 0, 0)
    m.turn(
        [(26, -38), (29, -37), (31, -34), (32, -28), (32, 36), (31.5, 38), (30.5, 39)],
        "plastico",
        ang=rx,
        n=96,
    )
    m.cyl(31.9, 1.3, "aco", y=26.7, ang=rx, n=96)
    m.cyl(27.6, 2, "grafite", y=-38.5, ang=rx, n=96)
    m.cyl(25.5, 0.5, "preto", y=-40.2, ang=rx, n=96)
    m.cyl(13.6, 2.5, "malha", y=-40.5, ang=rx, n=96)
    m.cyl(10.9, 0.65, "grafite", y=-42.8, ang=rx, n=80)
    m.turn(
        [(9.45, 43.42), (9.1, 43.85), (7.1, 44.45), (3.4, 44.91), (0.1, 45.02)],
        "lente",
        ang=rx,
        n=96,
    )
    m.cyl(9.2, 17.2, "cinza", 0, 14, -45, n=60)
    m.cyl(19, 5.1, "plastico", 0, 14, -50, bevel=1, n=64)
    m.obj("CAM", "ir")
    for a in np.arange(10) * pi / 5:
        m.cyl(2.28, 0.65, "acrilico", 20 * cos(a), -40.66, 20 * sin(a), ang=rx, n=30)
    m.obj("CABO")
    m.tube(
        [(0, 33, -15), (0, 56, -17), (-22, 72, -23), (-81, 50, -37), (-105, -4, -40)],
        2.05,
        "grafite",
        smooth=72,
        sides=14,
    )


def corte(m):
    # Meia via metalizada e duas trilhas. Janela em y=0.
    m.obj("VIA", "placa")
    semi = box(-2.8, 0, 2.8, 2.25)

    def circle(r):
        return Point(0, 0).buffer(r, quad_segs=60)

    m.put(geometry(semi - circle(0.395), -0.8, 1.6), "laminado")
    m.obj("VIA", "parede")
    m.put(geometry((circle(0.395) - circle(0.344)) & semi, -0.848, 1.696), "cobre2")
    for d in (-1, 1):
        m.obj("VIA", "cobre")
        pad = (
            circle(0.77) | box(0 if d == 1 else -2.8, -0.22, 2.8 if d == 1 else 0, 0.22)
        ) & semi
        m.put(geometry(pad - circle(0.344), 0.80 if d == 1 else -0.85, 0.05), "cobre2")
        m.obj("VIA", "mascara")
        m.put(
            geometry(semi - (pad | circle(0.77)), 0.80 if d == 1 else -0.85, 0.05),
            "laminado",
        )
        m.put(geometry(semi - circle(0.77), 0.85 if d == 1 else -0.88, 0.03), "mascara")
    # Um resistor SMD ampliado sobre dois depósitos de pasta.
    m.obj("SMT", "substrato")
    m.box(9, 5.4, 0.68, "laminado", b=-0.71)
    m.box(9, 5.4, 0.07, "mascara", b=-0.07)
    pads = []
    for d in (-1, 1):
        m.box(1.41, 1.98, 0.065, "ouro", 1.58 * d, 0, 0, 0.09)
        m.box(3, 0.47, 0.041, "trilha", 3.0 * d, 0, 0, 0.09)
        pads.append(box(d * 1.58 - 0.675, -0.90, d * 1.58 + 0.675, 0.90))
    m.obj("SMT", "estencil")
    m.put(geometry(box(-4, -2.25, 4, 2.25) - unary_union(pads), 0.07, 0.15), "aco")
    m.obj("SMT", "rodo")
    m.box(0.54, 4.03, 0.74, "grafite", b=0.22, r=0.08)
    m.obj("SMT", "resistor")
    m.box(3.24, 1.62, 0.58, "ceramica", b=0.191, r=0.1)
    m.box(2.27, 1.59, 0.12, "grafite", b=0.69, r=0.05)
    m.label("102", 0, 0, 0.812, 1.51, 0.81)
    for d in (-1, 1):
        m.box(0.51, 1.69, 0.72, "estanho", 1.39 * d, 0, 0.12, 0.063)
        m.obj("SMT", "pasta" + str(d))
        m.box(1.29, 1.74, 0.142, "aco", 1.58 * d, 0, 0.066, 0.05)
        m.obj("SMT", "solda")
        # Filete côncavo nas pontas.
        from shapely.geometry import Polygon

        ends = Polygon(
            [
                (d * x, y)
                for x, y in [
                    (1.26, 0.065),
                    (2.234, 0.065),
                    (2.17, 0.17),
                    (1.879, 0.22),
                    (1.76, 0.29),
                    (1.67, 0.53),
                    (1.60, 0.63),
                    (1.26, 0.34),
                ]
            ]
        )
        m.put(geometry(ends, -0.79, 1.58), "solda", rot=(90, 0, 0))
        m.obj("SMT", "resistor")
    m.obj("SMT", "bico")
    m.turn(
        [(0.48, 0.818), (0.54, 0.836), (0.54, 2.42), (0.79, 2.86), (0.79, 4)],
        "aco",
        n=48,
    )
    # Corte funcional, sem alegar a geometria interna do U8.
    for d in (-1, 1):
        m.obj("OPTO", "emissor" if d == -1 else "sensor")
        for z in (-1.1, 1.1):
            m.box(3.17, 0.56, 0.2, "estanho", d * 3.23, z, -0.13)
        m.box(1.74, 3, 0.33, "aco", d * 1.99, 0, 0.02)
        m.box(0.71, 1.26, 1.22, "tinta", d * 1.59, 0, 0.35)
        m.box(0.12, 1.1, 0.98, "N2" if d == -1 else "ouro", d * 1.19, 0, 0.49, 0.035)
        m.tube(
            [
                (1.65 * d, -0.33, 1.56),
                (1.83 * d, -0.67, 1.83),
                (2.1 * d, -1.29, 1.64),
                (2.85 * d, -1.10, 0),
            ],
            0.043,
            "ouro",
            33,
        )
        m.obj("OPTO", "tampa" if d == 1 else "base")
        m.box(
            7.06,
            4.21,
            1.51,
            "grafite",
            0,
            0,
            0.79 if d > 0 else -0.72,
            0.28,
            bevel=0.16,
        )
    m.obj("OPTO", "tampa")
    m.label("1008", 0, 0, 2.312, 4.4, 1.29, "laser")
    m.cyl(0.32, 0.04, "laser", -2.62, -1.31, 2.307)


def geometria():
    MAT.update(lente=("14294c", 0.66, 0.06), acrilico=("40101a", 0.62, 0.21))
    groups, v, f = pack()
    verts, faces = [v], [f]
    offset = len(v)
    m = Book()
    produto(m)
    corte(m)
    for key, (pos, tri, nrm) in m.global_parts():
        base, metal, rough = MAT[key[2]]
        attr = np.broadcast_to(
            [len(groups), *color(base), metal, rough, 0], (len(pos), 7)
        )
        groups.append(key)
        verts.append(np.column_stack([pos, nrm, attr]))
        faces.append(tri + offset)
        offset += len(pos)
    return groups, np.vstack(verts).astype("f4"), np.vstack(faces).astype("u4")
