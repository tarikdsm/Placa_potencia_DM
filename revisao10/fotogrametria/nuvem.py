"""Fusão de estereopares no sistema do CAD. Mantém vazias as regiões sem suporte."""

import argparse
import hashlib
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from estereo import par, pares
from scipy.ndimage import convolve1d, label
from vistas import AQUI, LOCAL, preparar

DESTINO = AQUI.parent / "3d" / "Frente_UDR.ply"
RELATORIO = AQUI / "nuvem.json"

step = np.array([0.16, 0.16, 0.16], "f4")
offset = np.array([0.35, 0.35, 1.0], "f4")
shape = np.ceil([101 / step[0], 76 / step[1], 29.5 / step[2]]).astype(int)


def recortar(xyz):
    x, y, z = xyz.T
    a = (x >= 0) & (x <= 100) & (y >= 0) & (y <= 75) & (z >= -0.46) & (z < 27.5)
    a &= (x - 75.5) * 15.7 < y * 24.5 + 0.01
    a &= (x <= 96.25) | (y < 33) | (y > 50.9)
    return a


def entrada(arquivo):
    with np.load(arquivo) as db:
        xyz, cor = db["xyz"], db["rgb"]
    ok = recortar(xyz)
    return xyz[ok], cor[ok]


def binar(xyz):
    return np.ravel_multi_index(np.floor((xyz + offset) / step).astype(int).T, shape)


def mesclar(pasta):
    c = np.zeros(shape, dtype="u1")
    files = sorted(Path(pasta).glob("*.npz"))
    for ar in files:
        xyz, cor = entrada(ar)
        idx = binar(xyz)
        # A indexação avançada incrementa uma vez por célula, mesmo com índices repetidos.
        c.ravel()[idx] += 1
    somas = np.zeros(shape, dtype="f4")
    convolve1d(c, np.float32([0.8, 1, 0.8]), 0, output=somas, mode="constant")
    for ax in (1, 2):
        convolve1d(somas, np.float32([0.8, 1, 0.8]), ax, output=somas, mode="constant")
    # Pelo menos 3 pares na célula e uma vizinhança com superfície consistente
    selec = (c >= 3) & (somas > 31)
    rotulos, _n = label(selec, np.ones((3, 3, 3), "u1"))
    npx = np.bincount(rotulos.ravel())
    selec &= npx[rotulos] >= 12
    del rotulos
    cells = np.flatnonzero(selec)
    fr = c.flat[cells]
    if not len(cells):
        raise ValueError("Nenhum ponto passou no filtro.")
    del somas, selec, c
    lookup = np.full(shape, -1, dtype="i4")
    lookup.ravel()[cells] = np.arange(len(cells))
    nums = np.zeros((len(cells), 7), dtype="f8")
    for ar in files:
        xyz, cor = entrada(ar)
        ix = lookup.ravel()[binar(xyz)]
        ok = ix >= 0
        for j, val in enumerate([*xyz.T, *cor.T, None]):
            nums[:, j] += np.bincount(ix[ok], val[ok] if val is not None else None, minlength=len(cells))
    return (nums[:, :3] / nums[:, 6:7]).astype("f4"), np.rint(nums[:, 3:6] / nums[:, 6:7]).astype("u1"), fr


FORMATO = np.dtype([("xyz", "<f4", (3,)), ("rgb", "u1", (3,)), ("pares", "u1")])


def ply(xyz, rgb, n):
    cabecalho = f"""ply
format binary_little_endian 1.0
comment UDR 11-03259-07 - R10 - optical study - front only - mm
comment X = x_mm - 50, Y = 37.5 - y_mm, Z = z_mm
element vertex {len(xyz)}
property float x
property float y
property float z
property uchar red
property uchar green
property uchar blue
property uchar pairs
end_header
"""
    v = np.empty(len(n), dtype=FORMATO)
    v["xyz"] = (xyz - [50, 37.5, 0]) * [1, -1, 1]
    v["rgb"] = rgb
    v["pares"] = n
    return cabecalho.encode("ascii") + v.tobytes()


def ler(arquivo=DESTINO):
    cab, conteudo = arquivo.read_bytes().split(b"end_header\n", 1)
    v = np.frombuffer(conteudo, dtype=FORMATO)
    if f"element vertex {len(v)}\n" not in cab.decode("ascii") or v["pares"].min() < 3:
        raise ValueError("Formato ou suporte geométrico inválido.")
    return v["xyz"], v["rgb"], v["pares"]


def verificar_ply():
    ficha = json.loads(RELATORIO.read_text())
    if hashlib.sha256(DESTINO.read_bytes()).hexdigest() != ficha["sha256"]:
        raise ValueError("O arquivo PLY diverge da referência.")
    xyz, _cor, n = ler()
    placa = xyz * [1, -1, 1] + [50, 37.5, 0]
    if not np.all(recortar(placa)) or len(xyz) != ficha["pontos"] or len(xyz) < 100000:
        raise ValueError("Faltam pontos ou o recorte está errado.")
    if len(list(pares())) != len(ficha["pares"]):
        raise ValueError("O número de pares diverge do previsto.")
    print(f"{len(xyz):,} pontos, de {n.min()} a {n.max()} pares por célula. SHA-256 conferido.")


def gerar(tmp, threads, comparar):
    pasta = tmp / "imagens"
    lotes = tmp / "pares"
    lotes.mkdir()
    preparar(pasta)

    def resolver(item):
        i, (a, b) = item
        xyz, rgb = par(pasta, a, b)
        np.savez(lotes / f"{i:03}.npz", xyz=xyz, rgb=rgb)
        if i % 10 == 0:
            print(f"Par {i + 1}   {a}   {b}   {len(xyz):,} amostras", flush=True)
        return [a, b, len(xyz)]

    with ThreadPoolExecutor(max_workers=threads) as fila:
        lotes_info = list(fila.map(resolver, enumerate(pares())))
    xyz, rgb, n = mesclar(lotes)
    dados = ply(xyz, rgb, n)
    resumo = {
        "pontos": len(xyz),
        "passo_mm": 0.16,
        "amostras": sum(q[2] for q in lotes_info),
        "sha256": hashlib.sha256(dados).hexdigest(),
        "pares": lotes_info,
    }
    if comparar:
        verificar_ply()
        if resumo != json.loads(RELATORIO.read_text()):
            raise ValueError("A reconstrução divergiu da referência. Confira versões e SIMD.")
        print("A reconstrução das imagens originais corresponde byte a byte ao PLY publicado.")
    else:
        DESTINO.parent.mkdir(parents=True, exist_ok=True)
        DESTINO.write_bytes(dados)
        RELATORIO.write_text(json.dumps(resumo, indent=1) + "\n")
        verificar_ply()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--threads", type=int, default=4, choices=range(1, 9))
    acao = ap.add_mutually_exclusive_group()
    acao.add_argument(
        "--conferir", action="store_true", help="Verifica o PLY e o relatório sem refazer a nuvem."
    )
    acao.add_argument(
        "--repetir", action="store_true", help="Recalcula todos os pares e compara sem gravar no projeto."
    )
    args = ap.parse_args()
    if args.conferir:
        verificar_ply()
    else:
        LOCAL.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="estereo-", dir=LOCAL) as tmp:
            gerar(Path(tmp), args.threads, args.repetir)
