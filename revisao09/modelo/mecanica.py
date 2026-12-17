"""Montagem mecânica de estudo em STEP AP214. Dimensões em mm.

A placa e o cobre vêm do KiCad. As peças são sólidos calculados a partir
das primitivas de componentes.py. Os corpos têm detalhes e terminais
ilustrativos. Não usar esta montagem para fabricar ou garantir folgas.
"""

import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
from collections import defaultdict
from functools import lru_cache
from math import atan2, degrees, pi
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq
import numpy as np
from componentes import fixacao, montar_corpos
from malhas import MAT, NOME, PADS, PCB, PECAS, ROOT, TEMP, Book, spline

CASO = TEMP / "step"
CASO.mkdir(parents=True, exist_ok=True)
DEST = ROOT / "resultados"
ARQ = PCB.parent / "3d/Placa_UDR_09.step"
PACOTE = DEST / "Placa_UDR_09.step.zip"
PLACA = CASO / "placa.step"
CORES = {
    "placa": "165f44",
    "face": "0c452f",
    "latão": "c3954a",
    "pad": "d6bc79",
    "mask": "0f6144",
    "seda": "edeedd",
}
GRUPOS = ["cobre", "ilhas", "vias", "seda_F", "seda_B", "mascara_F", "mascara_B", "substrato"]
MATERIAIS = ["latão", "pad", "latão", "seda", "seda", "mask", "mask", "placa"]


def color(k):
    rgb = CORES[k] if k in CORES else MAT[k][0]
    return cq.Color(*[b / 255 for b in bytes.fromhex(rgb)])


@lru_cache(None)
def paralelepipedo(w, h, z, raio):
    corpo = cq.Workplane("XY").box(w, h, z, centered=(True, True, False))
    if raio > 0.015:
        corpo = corpo.edges("|Z").fillet(min(raio, 0.475 * min(w, h)))
    return corpo.val()


def perfil(seq, graus=360):
    return cq.Workplane("XZ").polyline(seq).close().revolve(graus, (0, 0), (0, 1)).val()


def espira(r, voltas, z, h, fase, horizontal=False):
    # A bobina do filtro é horizontal. As quatro seções de T1 têm eixo Z.
    f = cq.Wire.makeHelix(float(h / voltas), float(h), float(r), lefthand=horizontal)
    if horizontal:
        return f.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, float(z), 10.61))
    return f.rotate((0, 0, 0), (0, 0, 1), fase).translate((0, 0, float(z)))


def varrer(e, r):
    anel = cq.Wire.makeCircle(float(r), e.startPoint(), e.tangentAt(0))
    return cq.Solid.sweep(anel, [], e, True, True)


def bola_pingos():
    # Calota arredondada para a resina. O relevo irregular fica no modelo de malhas.
    rings = [
        (5.31, 2.62, 0.08),
        (5.65, 3.08, 0.6),
        (5.01, 2.85, 1.79),
        (3.61, 2.26, 2.64),
        (1.9, 1.1, 3.09),
        (0.28, 0.21, 3.26),
    ]
    return cq.Solid.makeLoft(
        [cq.Wire.makeEllipse(a, b, (0, 0, z), (0, 0, 1), (1, 0, 0)) for a, b, z in rings]
    )


def coordenada(v):
    return tuple(float(x) for x in v)


class Corpos(Book):
    def __init__(self):
        super().__init__()
        self.dados = defaultdict(lambda: defaultdict(list))
        self.pos = cq.Location()

    def obj(self, r, group=""):
        self.ref = r
        self.group = group
        self.pos = cq.Location()
        return self

    def place(self, p, ang=None):
        self.pos = cq.Location(*coordenada(p), *coordenada(ang if ang is not None else [0, 0, 0]))

    def inserir(self, geo, mat, x=0, y=0, z=0, ang=None):
        loc = cq.Location(float(x), float(y), float(z), *coordenada(ang if ang is not None else [0, 0, 0]))
        inst = geo.moved(self.pos * loc)
        if not geo.isValid() or len(geo.Solids()) == 0:
            raise ValueError((self.ref, self.group, mat, "sólido inválido"))
        self.dados[self.ref][self.group, mat].append(inst)

    def put(self, geo, mat, xyz=(0, 0, 0), rot=None):
        # Na malha estes detalhes são abertos. No STEP a folha é um sólido com fenda.
        if mat == "folha":
            folha = perfil([(9.2, 5.7), (9.36, 5.7), (9.36, 11.7), (9.2, 11.7)], degrees(2 * pi - 0.05))
            self.inserir(folha, mat, ang=[0, 0, degrees(0.59) - 90])
        elif mat == "aco":
            r = PECAS[self.ref]["w"] * 0.5
            h = PECAS[self.ref]["z"]
            phi = {"XC1": 90, "XC2": -135, "XC6": -90}[self.ref]
            faixa = perfil([(r, 3.11), (r + 0.016, 3.11), (r + 0.016, h - 0.3), (r, h - 0.3)], degrees(0.57))
            self.inserir(faixa, mat, ang=[0, 0, phi - degrees(0.285)])
        elif mat == "azul":
            v = geo[0]
            x, y, z = v.min(axis=0)
            a, b, _ = v.max(axis=0)
            r = float(PECAS[self.ref]["w"] * 0.46 - 0.23)
            corte = cq.Solid.makeCylinder(r, 0.015, (0, 0, float(z))).intersect(
                cq.Solid.makeBox(2 * r + 2, float(b - y), 0.015, (-r - 1, float(y), float(z)))
            )
            self.inserir(corte, mat)
        else:
            raise ValueError((self.ref, self.group, mat))

    def label(self, *args, **kwargs):
        """No STEP as referências estão na árvore de montagem."""

    def box(self, w, h, z, mat, x=0, y=0, b=0, r=0.15, ang=None, bevel=0.08, n=4):
        self.inserir(paralelepipedo(w, h, z, r), mat, x, y, b, ang)

    def cyl(self, r, h, mat, x=0, y=0, b=0, ang=None, n=48, bevel=0.08):
        self.inserir(cq.Solid.makeCylinder(float(r), float(h)), mat, x, y, b, ang)

    def turn(self, r, mat, x=0, y=0, b=0, ang=None, n=48, fill=True):
        pts = [(float(a), float(z)) for a, z in r]
        if self.ref == "T1" and self.group in ("carretel", "isolamento"):
            if self.group == "isolamento":
                pts += [(9.12, 13.83), (9.12, 3.11)]
        else:
            pts += [(0, pts[-1][1]), (0, pts[0][1])]
        self.inserir(perfil(pts), mat, x, y, b, ang)

    def tube(self, pts, r, mat, smooth=None, sides=9):
        v = np.float64(pts)
        if self.ref == "XG1":
            self.inserir(bola_pingos(), mat)
            return
        if mat == "borracha" and self.group == "chicote":
            return  # A trama com 0,064 mm de raio permanece no GLB.
        if mat == "cola":
            # A aproximação mecânica mantém o eixo e a largura média de cada filete.
            r = float(np.median(r))
            v = v[::3] if len(v) % 3 == 1 else np.vstack((v[::3], v[-1]))
        if self.ref == "T1" and mat in ("N1", "N2", "N3", "N4") and len(v) > 100:
            espiras = (len(v) - 1) // 52
            e = espira(
                np.linalg.norm(v[0, :2]), espiras, v[0, 2], v[-1, 2] - v[0, 2], degrees(atan2(*v[0, 1::-1]))
            )
            corpo = varrer(e, r)
        elif self.ref == "XL1" and len(v) == 300:
            e = espira(v[0, 0], 8, v[0, 1], v[-1, 1] - v[0, 1], 0, True)
            corpo = varrer(e, r)
        else:
            # Nos contatos curtos, uma seção circular ao longo da curva de controle.
            if smooth:
                v = spline(v, min(18, smooth))
            e = cq.Edge.makeSpline([cq.Vector(*u) for u in v])
            corpo = varrer(e, r)
        self.inserir(corpo, mat)

    def soldas(self):
        self.obj("Soldas")
        for p in PADS.values():
            if not p["drill"]:
                continue
            x, y = p["x"] - 50, 37.5 - p["y"]
            dz = (
                1.33
                if p["spot"] in ["S24", "S25", "S26", "S27", "S28", "S32", "S33"]
                else (0.52 if p["spot"] in ["S" + str(k) for k in range(35, 43)] else 0.92)
            )
            r = p["drill"] * 0.39
            a = p["w"] * 0.5
            self.place((x, y, -1.6), (180, 0, 0))
            self.cyl(r, 1.6 + dz + 0.31, "estanho", b=-1.6)
            self.turn(
                [
                    (a, 0.04),
                    (a * 0.94, 0.118),
                    (a * 0.8, 0.235),
                    (a * 0.66, 0.33),
                    (r * 1.18, dz * 0.75),
                    (r, dz),
                ],
                "solda",
            )

    def conjunto(self):
        for ref, gr in self.dados.items():
            parte = cq.Assembly(name=ref)
            for (grupo, mat), itens in gr.items():
                chave = "_".join(t for t in (ref, grupo, mat) if t)
                parte.add(cq.Compound.makeCompound(itens), name=chave, color=color(mat))
            if ref in PECAS:
                p = PECAS[ref]
                b = p["face"] == "B"
                loc = cq.Location(p["x"] - 50, 37.5 - p["y"], -1.6 if b else 0, 180 if b else 0, 0, 0)
            else:
                loc = cq.Location()
            yield ref, parte, loc


def placa_kicad(cache=False):
    src = PCB / (NOME + ".kicad_pcb")
    flags = [
        "--no-components",
        "--cut-vias-in-body",
        "--include-pads",
        "--include-tracks",
        "--include-zones",
        "--include-soldermask",
        "--include-silkscreen",
        "--user-origin",
        "148.5x105mm",
    ]
    assinatura = hashlib.sha256(src.read_bytes() + str(flags).encode()).hexdigest()
    chave = PLACA.with_suffix(".sha256")
    if not (cache and PLACA.exists() and chave.exists() and chave.read_text() == assinatura):
        cli = ROOT / ".local/bin/kicad-cli"
        subprocess.run(
            [
                str(cli) if cli.exists() else "kicad-cli",
                "pcb",
                "export",
                "step",
                "-f",
                *flags,
                "-o",
                str(PLACA),
                str(src),
            ],
            check=True,
        )
        chave.write_text(assinatura)
    item = cq.Assembly.importStep(str(PLACA))
    assert len(item.children) == 8
    # KiCad exporta as faces da máscara e da serigrafia como superfícies.
    # O laminado vai de 0 a 1,51 mm. Alinhamos o plano médio da placa a Z=-0,8.
    pci = cq.Assembly(name="PCI")
    for k, mat, part in zip(GRUPOS, MATERIAIS, item.children):
        geo = part.toCompound()
        b = geo.BoundingBox()
        if k == "substrato":
            assert (
                max(
                    abs(x - y)
                    for x, y in zip(
                        (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax), (-50, 50, -37.5, 37.5, 0, 1.51)
                    )
                )
                < 0.001
            )
        if k.endswith("_F"):
            assert b.zmin > 1.5
        if k.endswith("_B"):
            assert b.zmax < 0.0
        assert geo.isValid(), k
        pci.add(geo, name=k, color=color(mat))
    return pci


def exportar(cache=False):
    DEST.mkdir(exist_ok=True)
    pilha = cq.Assembly(name="UDR_09")
    pilha.add(placa_kicad(cache), name="PCI", loc=cq.Location((0, 0, -1.555)))
    s = Corpos()
    fixacao(s)
    montar_corpos(s)
    s.soldas()
    for ref, parte, loc in s.conjunto():
        pilha.add(parte, name=ref, loc=loc)
    print(len(pilha.children), "grupos principais", flush=True)
    tmp = CASO / ARQ.name
    pilha.export(str(tmp), exportType="STEP", write_pcurves=False)
    print("STEP", tmp.stat().st_size, flush=True)
    return tmp


def malhas_glb():
    """Limites externos em milímetros usando os acessores de posição do arquivo do visualizador."""
    with (ARQ.parent / "UDR_09.glb").open("rb") as ar:
        assert ar.read(4) == b"glTF"
        ar.seek(12)
        tamanho, ident = struct.unpack("<II", ar.read(8))
        assert ident == 0x4E4F534A
        dados = json.loads(ar.read(tamanho))
    pontos = defaultdict(list)
    for obj in dados["meshes"]:
        ref, _, mat = obj["name"].split("__")
        if ref not in PECAS or mat in ("seda", "tinta", "laser"):
            continue
        for prim in obj["primitives"]:
            a = dados["accessors"][prim["attributes"]["POSITION"]]
            for side in ("min", "max"):
                x, y, z = a[side]
                pontos[ref].append(np.array([x, -z, y]) * 1000)
    return {k: np.r_[np.min(v, axis=0), np.max(v, axis=0)] for k, v in pontos.items()}


def verificar(path):
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib

    def limites(forma):
        b = Bnd_Box()
        BRepBndLib.AddOptimal_s(forma.wrapped, b, False, False)
        return np.array(b.Get())

    requeridos = {k for k, v in PECAS.items() if v["status"] in (1, 3)}
    txt = path.read_bytes()
    assert b"/home/" not in txt
    produtos = set(v.decode("ascii", "replace") for v in re.findall(rb"PRODUCT\('([^']+)'", txt))
    assert requeridos <= produtos, sorted(requeridos - produtos)
    ordem = [
        r
        for entrada in re.findall(rb"PRODUCT\('([^']+)'", txt)
        if (r := entrada.decode("ascii", "replace")) in requeridos | {"PCI", "Soldas", "Fixacao"}
    ]
    assert len(ordem) == len(requeridos) + 3
    del txt
    caixas = malhas_glb()
    assert set(caixas) == requeridos
    modelo = cq.Assembly.importStep(str(path))
    print("Reaberto", len(modelo.children), flush=True)
    assert len(modelo.children) == len(requeridos) + 3
    tot = 0
    problemas = []
    diffs = {}
    todos = []
    for ref, item in zip(ordem, modelo.children):
        parte = item.toCompound()
        medida = limites(parte)
        todos.append(medida)
        if ref in caixas:
            delta = np.max(abs(caixas[ref] - medida))
            assert delta < (0.45 if ref == "XG1" else 0.08), (ref, delta, medida, caixas[ref])
            diffs[ref] = round(float(delta), 5)
        pedacos = parte.Solids()
        if not parte.isValid():
            problemas.append(item.name)
        tot += len(pedacos)
    assert not problemas, problemas
    b = np.r_[np.min(np.array(todos)[:, :3], axis=0), np.max(np.array(todos)[:, 3:], axis=0)]
    print(
        "Maior desvio de contorno por peça:",
        max((v, k) for k, v in diffs.items() if k != "XG1"),
        "mm. Resina:",
        diffs["XG1"],
        "mm.",
        flush=True,
    )
    print(tot, "sólidos · extremos", b.round(3), flush=True)
    return {
        "grupos": len(modelo.children),
        "solidos": tot,
        "caixa_mm": b.round(4).tolist(),
        "desvio_mm": diffs,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--cache", action="store_true", help="Reutiliza o STEP intermediário do KiCad para a mesma placa."
    )
    ap.add_argument("--conferir", action="store_true", help="Confere o STEP já gerado.")
    ap.add_argument("--pacote", action="store_true", help="Compacta o STEP verificado e o guia.")
    args = ap.parse_args()
    path = ARQ if args.conferir else exportar(args.cache)
    rel = verificar(path)
    if not args.conferir:
        shutil.copyfile(path, ARQ)
    if args.pacote or not args.conferir:
        DEST.mkdir(exist_ok=True)
        with ZipFile(PACOTE, "w", compression=ZIP_DEFLATED, compresslevel=8) as z:
            z.write(ARQ, ARQ.name)
            notas = Path(__file__).resolve().parent / "MECANICA.md"
            if notas.exists():
                z.write(notas, "LEIA-ME.md")
        print(PACOTE, flush=True)
    (CASO / "relatorio.json").write_text(json.dumps(rel, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
