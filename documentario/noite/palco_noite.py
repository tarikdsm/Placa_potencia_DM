"""Câmera, óptica e conexão RJ45 da animação. Sem mudança no CAD da fonte."""

import numpy as np
from base import AQUI
from motor import MAT, Filme3D, color
from palco import Estudio

# isort: split
from malhas import Book
from objetos import EXTRAS, geometria

NOVOS = "RJ LENTE"
FIO = [
    (0, 76, 79),
    (0, 89, 79),
    (2, 103, 78),
    (18, 124, 63),
    (23, 125, 33),
    (25, 125, 1),
    (56, 123, -36),
    (75, 142, -64),
]


def geometria_noite():
    MAT.update(
        gel=("6ca6ba", 0.16, 0.25),
        rede=("18adbc", 0.07, 0.38),
        polido=("1c3545", 0.78, 0.29),
        luz=("64dbff", 0.81, 0.21),
    )
    dados, verts, faces = geometria()
    V, F = [verts], [faces]
    m = Book()
    # Plugue apenas ilustrativo. Sem pinagem nem rotas de PCB implícitas.
    m.obj("RJ", "bico")
    m.box(11.7, 12.7, 7.7, "gel", 0, 63.85, 75.6, 0.62, bevel=0.28)
    m.box(12.5, 6.2, 8.4, "aco", 0, 68.4, 75.2, 0.5, bevel=0.26)
    for j in range(8):
        m.box(0.49, 6.46, 1.18, "ouro", -3.55 + j * 1.02, 61.47, 82.71, 0.09)
    m.box(5.5, 12.4, 0.93, "gel", 0, 65.2, 73.98, 0.36, ang=(-12, 0, 0))
    m.obj("RJ", "capa")
    m.box(13.07, 5.7, 10.1, "rede", 0, 73.4, 74.1, 1.1, bevel=0.87)
    for j in range(5):
        m.cyl(
            5.22 - j * 0.43,
            1.55,
            "rede",
            0,
            76.1 + j * 1.88,
            79,
            ang=(-90, 0, 0),
            bevel=0.36,
            n=40,
        )
    m.obj("RJ", "fio")
    m.tube(FIO, 2.89, "rede", smooth=132, sides=24)
    m.obj("LENTE", "aro")
    for j in range(4):
        r = 13.56 - j * 0.82
        z = 43.06 + j * 0.144
        m.turn(
            [
                (r, z - 0.24),
                (r, z),
                (r - 0.11, z + 0.06),
                (r - 0.48, z + 0.06),
                (r - 0.56, z),
            ],
            "polido" if j != 2 else "aco",
            ang=(90, 0, 0),
            n=144,
            fill=False,
        )
    m.turn(
        [(9.8, 43.4), (9.8, 43.65), (9.65, 43.8), (9.49, 43.65)],
        "luz",
        ang=(90, 0, 0),
        n=144,
        fill=False,
    )
    for j in range(6):
        phi = np.pi * (j + 0.5) / 3
        x, y = 28.8 * np.cos(phi), 28.8 * np.sin(phi)
        m.cyl(1, 1.65, "polido", x, -38.6, y, ang=(90, 0, 0), n=24)
        m.cyl(0.55, 0.3, "grafite", x, -40.08, y, ang=(90, 0, 0), n=6)
    start = len(verts)
    for key, (pos, tri, normals) in m.global_parts():
        rgb, metal, rough = MAT[key[2]]
        attr = np.broadcast_to(
            [len(dados), *color(rgb), metal, rough, 0], (len(pos), 7)
        )
        dados.append(key)
        V.append(np.column_stack([pos, normals, attr]))
        F.append(tri + start)
        start += len(pos)
    return dados, np.vstack(V).astype("f4"), np.vstack(F).astype("u4")


class Noite(Estudio):
    def __init__(self, w):
        Filme3D.__init__(
            self,
            w,
            w * 16 // 9,
            4,
            2048,
            geometria=geometria_noite,
            fundo=AQUI / "noite.frag",
        )
        especiais = EXTRAS + " " + NOVOS
        self.original = self.group(
            " ".join({r for r, k, m in self.info} - set(especiais.split()))
        )
        self.base[self.group(especiais), 4, 0] = 0
        self.pts = None
        self.reset()
