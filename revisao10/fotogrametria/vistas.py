"""Vistas da frente, com origem no canto superior esquerdo e Z para fora em mm."""

import csv
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
LOCAL = RAIZ / ".local/r10/fotogrametria"
MARCAS = np.array([[5.1, 16.65, 0], [94.98, 22.86, 0], [5.1, 70.10, 0], [94.96, 70.12, 0]])
ORIGINAIS = [1, 3, 4, 5, 6, 10, 11, 12, 13, 14]
VIDEOS = {53: (365, 18), 54: (368, 18), 56: (437, 25)}
cv.setNumThreads(1)


def fontes():
    arqs = {}
    for linha in (AQUI / "fontes.sha256").read_text().splitlines():
        codigo, nome = linha.split("  ")
        p = RAIZ / nome
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != codigo:
                raise ValueError(f"A fonte mudou desde a calibração de referência. Rever {nome}.")
        arqs[p.name] = p
    return arqs


def nomes():
    return [f"f{i:02}/{i:02}.jpg" for i in ORIGINAIS] + [
        f"v{i}/{j:03}.png" for i, (quadros, passo) in VIDEOS.items() for j in range(5, quadros, passo)
    ]


def fotos():
    """Leitura sequencial desde o primeiro quadro, sem saltos por tempo e sem nova compressão com perda."""
    arqs = fontes()
    for i in ORIGINAIS:
        k = f"f{i:02}/{i:02}.jpg"
        yield k, cv.imread(str(arqs[f"{i:02}.jpg"]))
    for i, (quadros, passo) in VIDEOS.items():
        cap = cv.VideoCapture(str(arqs[f"IMG_95{i}.mov"]))
        try:
            indice = 0
            while cap.grab():
                if indice % passo == 5:
                    ok, img = cap.retrieve()
                    if not ok:
                        raise OSError(f"Falha na leitura de {i}, quadro {indice}.")
                    yield f"v{i}/{indice:03}.png", img
                indice += 1
            if indice != quadros:
                raise ValueError(f"IMG_95{i} possui {indice} quadros neste decodificador. Verificar o lote.")
        finally:
            cap.release()


def preparar(destino):
    """Recria os arquivos temporários a partir das fontes que tiveram o hash conferido."""
    for k, img in fotos():
        p = destino / k
        p.parent.mkdir(parents=True, exist_ok=True)
        if k.startswith("f"):
            original = RAIZ / "fotos/originais" / p.name
            if p.is_symlink() and p.resolve() == original:
                continue
            p.symlink_to(original)
        elif not cv.imwrite(str(p), img, [cv.IMWRITE_PNG_COMPRESSION, 1]):
            raise OSError(p)
    if {str(f.relative_to(destino)) for f in destino.glob("*/*")} != set(nomes()):
        raise ValueError(f"Conjunto temporário de vistas inesperado em {destino}")


def poses(arquivo=AQUI / "poses.json"):
    return {
        k: (np.array(c), np.array(r), np.array(param), w, h)
        for k, (c, r, param, w, h) in json.loads(arquivo.read_text()).items()
    }


def controles():
    with (AQUI / "controle.csv").open() as f:
        return [
            (r["vista"], int(r["furo"]) - 1, np.array([float(r["u_px"]), float(r["v_px"])]))
            for r in csv.DictReader(f, delimiter=";")
        ]


def projetar(cam, p):
    """SIMPLE_RADIAL. O centro do primeiro pixel é (0.5,0.5) no COLMAP e (0,0) no OpenCV."""
    c, r, (f, a, b, k), _w, _h = cam
    q = (p - c) @ r.T
    xy = q[..., :2] / q[..., 2:]
    return xy * (1 + k * np.sum(xy * xy, axis=-1, keepdims=True)) * f + [a, b] - 0.5


def interseccao(cam, uv, z=0.0):
    """UV usa coordenadas COLMAP. Inverte a pequena distorção radial por iteração de ponto fixo."""
    c, r, (f, a, b, k), _w, _h = cam
    d = (np.array(uv) - [a, b]) / f
    v = d.copy()
    for _ in range(12):
        v = d / (1 + k * (v @ v))
    raio = r.T @ np.r_[v, 1]
    return c + raio * (z - c[2]) / raio[2]


def verificar(cams):
    for k, (c, r, params, w, h) in cams.items():
        if c[2] <= 0 or not np.allclose(r @ r.T, np.eye(3)) or not np.isclose(np.linalg.det(r), -1):
            raise ValueError(f"Orientação de câmera inválida em {k}")
    desvios = {}
    for k, i, uv in controles():
        if k not in cams:
            continue
        pt = interseccao(cams[k], uv)
        if not np.allclose(projetar(cams[k], pt) + 0.5, uv, atol=1e-5, rtol=0):
            raise ValueError(f"Erro na projeção de ida e volta em {k}")
        grupo = k[:3] if k[0] == "v" else "fotos"
        desvios.setdefault(grupo, []).append(np.linalg.norm(pt - MARCAS[i]))
    medidas = {}
    for g, lista in sorted(desvios.items()):
        med, p90, mx = np.quantile(lista, [0.5, 0.9, 1]).round(4)
        medidas[g] = [len(lista), float(med), float(p90), float(mx)]
        print(f"{g:6} {len(lista):2} centros   mediana {med:.3f}   p90 {p90:.3f}   máximo {mx:.3f} mm")
    return medidas
