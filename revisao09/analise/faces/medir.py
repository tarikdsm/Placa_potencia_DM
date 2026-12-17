"""Registro de frente e verso e medidas ópticas junto à chave do primário.

A hipótese elétrica, o roteamento e as peças em 3D não entram nos perfis.
Os pontos A–I são centros manuais em pixels, usados para conferir o registro.
"""

import csv
import json
from itertools import product
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.stats import theilslopes

DIR = Path(__file__).resolve().parent
REV = DIR.parents[1]
FOTOS = REV.parent / "fotos/originais"

# Centros do modelo na ordem esquerda superior, direita superior, esquerda inferior e direita inferior.
FUROS = np.float32([(5.10, 16.65), (94.98, 22.86), (5.10, 70.10), (94.96, 70.12)])
# Centros das coroas de cobre em pixels na orientação nativa dos JPEGs.
# A leitura da 12 foi feita com giro de 90º anti-horário. Aplicamos o giro inverso aqui.
ANCORAS = {
    1: [[164.3, 365.4], [978.5, 395.8], [162.3, 854.5], [1003.6, 836.1]],
    12: [[2879 - y, x] for x, y in [(416.5, 1380.0), (2033.8, 1473.5), (320.6, 2369.9), (2038, 2441.1)]],
    14: [[126.6, 339.3], [793.0, 393.7], [114.0, 733.7], [789.1, 746.8]],
}


def ler(p):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def gravar(p, nomes, linhas):
    with (DIR / p).open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter=";", lineterminator="\n")
        out.writerow(nomes.split())
        out.writerows(linhas)


def matrizes():
    h = {n: cv.getPerspectiveTransform(np.float32(v), FUROS) for n, v in ANCORAS.items()}
    h.update(
        {
            int(d["foto"]): np.float64(json.loads(d["H_pixel_para_mm"]))
            for d in ler(REV / "dados/registro.csv")
        }
    )
    return h


def homografia(h, xy):
    pts = np.float64(xy)
    return cv.perspectiveTransform(pts.reshape(-1, 1, 2), h).reshape(pts.shape)


def centro(pontos):
    return np.median(np.float64(pontos), axis=0)


def conferir(h):
    linhas = []
    grupos = {}
    for r in ler(DIR / "marcas.csv"):
        n = int(r["foto"])
        tag = r["ponto"]
        face = "F" if n in ANCORAS else "B"
        xy = homografia(h[n], [r["u_original"], r["v_original"]])
        linhas.append((r["foto"], tag, face, *xy.round(3)))
        grupos.setdefault(tag, {"F": [], "B": []})[face].append(xy)
    gravar("centros.csv", "foto ponto face x_mm y_mm", linhas)
    sinais = []
    erros = []
    for p, faces in sorted(grupos.items()):
        f, b = faces["F"], faces["B"]
        dif = ""
        if f and b:
            desv = np.linalg.norm(centro(f) - centro(b))
            dif = round(desv, 3)
            erros.append(desv)
        # O verso é a referência em milímetros. Ponto C aparece só na frente.
        sinais.append((p, len(f), len(b), *centro(b or f).round(2), dif))
    gravar("referencias.csv", "ponto n_frente n_verso x_mm y_mm distancia_centros_mm", sinais)
    print(
        len(linhas),
        "marcações,",
        len(erros),
        "pontos compartilhados. Distância mediana e máxima em mm",
        np.round([np.median(erros), max(erros)], 3),
    )


def rgb(n):
    p = FOTOS / f"{n:02}.jpg"
    img = cv.imread(str(p))
    if img is None:
        raise FileNotFoundError(p)
    return cv.cvtColor(img, cv.COLOR_BGR2RGB)


def amostrar(h, img, x, y):
    uv = homografia(np.linalg.inv(h), np.dstack((x, y)))
    if (uv < 0).any() or (uv >= [img.shape[1] - 1, img.shape[0] - 1]).any():
        raise ValueError("Perfil fora da imagem")
    return cv.remap(img, uv.astype(np.float32), None, cv.INTER_LINEAR).astype(float)


def extrair(h, img, contraste=8, eixo=44.72):
    """Procura o centro da faixa pelo nível intermediário local de cada borda."""
    xs = np.linspace(15.15, 16.35, 25)
    offsets = np.linspace(-0.65, 0.65, 131)
    x, t = np.meshgrid(xs, offsets, indexing="ij")
    r = amostrar(h, img, x, x + eixo + t)[:, :, 0]
    pontos = []
    for u, v in zip(xs, r, strict=True):
        meio = np.abs(offsets) < 0.249
        pico = int(np.argmax(np.where(meio, v, -1)))
        antes = v[:pico].min()
        depois = v[pico:].min()
        if min(v[pico] - antes, v[pico] - depois) < contraste:
            continue
        a = np.flatnonzero(v[:pico] < (v[pico] + antes) * 0.5)[-1]
        b = np.flatnonzero(v[pico:] < (v[pico] + depois) * 0.5)[0] + pico
        medio = (offsets[a] + offsets[b]) / 2
        pontos.append((u, medio + u + eixo))
    return np.array(pontos)


def ajustar(pontos):
    if len(pontos) < 3:
        return None
    a, b, _, _ = theilslopes(pontos[:, 1], pontos[:, 0], method="joint")
    return np.array([a, b, a * 13.45 + b, a * 16.70 + b])


def janelas(h, img):
    x, y = np.meshgrid(np.linspace(13.41, 13.57, 17), np.linspace(58.00, 58.16, 17))
    return [np.median(amostrar(h, img, x, y + dy)[:, :, 0]) for dy in (0, 1.05)]


def medir(h):
    linhas = []
    centros = []
    for n in [7, 8, 18, 20, 21]:
        img = rgb(n)
        cor = janelas(h[n], img)
        for limite, eixo in product([5, 8, 12, 16], [44.52, 44.72, 44.92]):
            p = extrair(h[n], img, limite, eixo)
            resultado = ajustar(p)
            if limite == 8 and eixo == 44.72:
                for x, y in p:
                    centros.append((f"{n:02}", round(x, 3), round(y, 3)))
            valores = resultado.round(4) if resultado is not None else [""] * 4
            linhas.append((f"{n:02}", limite, eixo, len(p), *valores, *cor))
            if limite == 8 and eixo == 44.72:
                print(n, len(p), valores, list(map(float, cor)))
    gravar("eixos.csv", "foto x_mm y_mm", centros)
    gravar(
        "diagonal.csv",
        "foto contraste_minimo eixo_y_menos_x perfis_aceitos inclinacao intercepto_mm y_em_x13_45_mm y_em_x16_70_mm vermelho_XSM2 vermelho_XSM1",
        linhas,
    )


def principal():
    h = matrizes()
    registros = []
    for n, ancoras in ANCORAS.items():
        if not np.allclose(homografia(h[n], ancoras), FUROS, atol=0.001):
            raise ArithmeticError("As quatro âncoras não coincidem")
        registros.append((f"{n:02}", json.dumps(ancoras), json.dumps(h[n].tolist())))
    gravar("frente.csv", "foto quatro_centros_px H_pixel_para_mm", registros)
    conferir(h)
    medir(h)


if __name__ == "__main__":
    principal()
