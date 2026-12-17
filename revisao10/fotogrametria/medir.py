"""Mede os topos nos arquivos originais, independentemente do desenho em KiCad.

A imagem é amostrada sobre uma hipótese inicial de altura z0. Mudar z0 para z
desloca cada amostra em (z-z0)*(Cxy-u)/(Cz-z0), onde C é o centro da câmera.
Ajustamos simultaneamente as bordas ou o círculo e a altura.
"""

import argparse
import csv
import io
import json

import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from vistas import AQUI, LOCAL, fotos, poses, projetar, verificar

# x, y, z de partida, comprimento X, comprimento Y, busca normal em ±mm, contraste.
# A faixa em X da aba de XQ1 é maior que a de Y por causa dos chanfros.
CAIXAS = {
    "C23": (82.1, 60.25, 14.6, 8.5, 18.0, 2.1, "claro"),
    "XC5": (60.35, 42.9, 12.1, 6.0, 13.0, 1.3, "claro"),
    "XQ1.aba": (20.15, 53.6, 13.75, 9.4, 1.3, 0.66, "claro"),
    "XQ1.corpo": (20.05, 56.1, 12.5, 10.1, 3.4, 0.98, "ambos"),
    "XL2": (52.56, 14.39, 6.0, 12.6, 12.6, 1.65, "claro"),
    "PC23": (51.1, 5.0, 1.15, 3.28, 1.73, 0.65, "claro"),
    "PR11": (46.85, 6.52, 0.46, 1.45, 0.69, 0.55, "ambos"),
    "PC56.2": (35.45, 3.8, 0.16, 1.55, 3.38, 0.82, "claro"),
    "PC56.1": (35.45, 9.4, 0.16, 1.55, 3.38, 0.82, "claro"),
    "PQ9": (41.86, 15.4, 1.0, 6.0, 5.0, 0.75, "escuro"),
    "PQ17": (64.55, 11.5, 1.0, 5.0, 6.0, 0.85, "escuro"),
    "PQ16": (64.55, 18.2, 1.0, 6.0, 5.0, 0.78, "escuro"),
    "XBR1": (54.55, 61.15, 15.0, 3.7, 19.8, 1.6, "ambos"),
    "XF1": (70.7, 32.95, 8.0, 9.5, 4.4, 1.2, "ambos"),
    "XJ2": (84.04, 11.55, 5.4, 6.8, 4.3, 1.3, "claro"),
}
# Posições auxiliares em alturas impostas, quando há solda, sombra ou reflexos fortes.
ALTURAS = {
    "PC56.1": 0.0,
    "PC56.2": 0.0,
    "PQ9": 1.0,
    "PQ17": 1.1,
    "PQ16": 1.1,
    "XBR1": 14.5,
    "XF1": 8.0,
    "XJ2": 5.7,
}
# x, y, z, raio de partida, busca radial em ±mm
CIRCULOS = {
    "XC1": (47.45, 43.5, 26.5, 6.4, 2.0),
    "XC2": (45.4, 61.4, 18.3, 4.4, 1.5),
    "XC6": (18.8, 65.7, 11.8, 1.58, 0.92),
    "PC58": (42.2, 6.3, 6.05, 3.04, 1.05),
    "XC3": (14.5, 11.9, 12.24, 4.9, 1.2),
    "XC4": (25.9, 11.9, 12.2, 4.9, 1.2),
    "PC64": (72.1, 11.2, 7.9, 3.1, 1.1),
    "PC5": (83.3, 17.85, 7.9, 3.1, 1.1),
}
ANEL_INTERNO = {"XC1", "XC2", "XC6"}


def pico(g, m):
    # Parábola nos três pixels adjacentes ao pico da derivada.
    return np.clip(0.5 * (g[m - 1] - g[m + 1]) / (g[m - 1] - 2 * g[m] + g[m + 1] + 1e-8), -1.0, 1.0)


def bordas(cam, img, ref):
    a, b, z, w, h, lim, tipo = CAIXAS[ref]
    centro = [a, b, z]
    for i in range(4):
        j = i // 2
        sinal = (-1) ** i
        base = centro[j] - sinal * [w, h][j] / 2
        delta = 1.39 if j == 0 and ref == "XQ1.aba" else lim
        t = (h if j == 0 else w) * 0.32
        ts, onda = np.meshgrid(np.linspace(-t, t, 19), np.linspace(-delta, delta, 101), indexing="ij")
        p = np.zeros((*ts.shape, 3)) + centro
        p[:, :, j] = base + onda
        p[:, :, 1 - j] += ts
        uv = projetar(cam, p)
        if np.any(uv < 2) or np.any(uv > np.array(cam[-2:]) - 3):
            continue
        am = cv.remap(img, uv.astype("f4"), None, cv.INTER_LINEAR).astype(float)
        azul = am[:, :, 0]
        passo = 2 * delta / 100

        def derivada(linhas, passo=passo, sinal=sinal):
            grad = gaussian_filter1d(linhas, 0.112 / passo, order=1, axis=-1) * sinal
            if tipo == "ambos":
                return np.abs(grad)
            return -grad if tipo == "escuro" else grad

        grad = derivada(np.median(azul, axis=0)) * 0.225 / passo
        interior = np.abs(onda[0]) < delta - 0.16
        m = np.argmax(grad * interior)
        if not interior[m] or grad[m] < 13:
            continue
        x = onda[0, m]
        perf = derivada(azul)
        desvios = onda[0, (perf * interior).argmax(axis=1)] - x
        if np.mean(np.abs(desvios) < 0.23) < 0.53:
            continue
        u = base + x + pico(grad, m) * passo
        f = (cam[0][j] - u) / (cam[0][2] - z)
        yield i, u, f


def radiais(cam, img, ref):
    a, b, z, rad, dr = CIRCULOS[ref]
    t, ran = np.meshgrid(np.deg2rad(np.arange(0, 360, 5)), np.linspace(-dr, dr, 87), indexing="ij")
    p = np.zeros((*t.shape, 3)) + [a, b, z]
    direcao = np.stack([np.cos(t), np.sin(t)], axis=2)
    p[:, :, :2] += (rad + ran)[:, :, None] * direcao
    uv = projetar(cam, p)
    bons = np.all((uv >= 1) & (uv <= np.array(cam[-2:]) - 2), axis=(1, 2))
    if not any(bons):
        return
    im = cv.remap(img, uv[bons].astype("f4"), None, cv.INTER_LINEAR).astype(float)
    linhas = im.mean(axis=2) if ref in ANEL_INTERNO else im[:, :, 0]
    passo = dr / 43
    grad = gaussian_filter1d(linhas, 0.097 / passo, order=1, axis=1) * (-0.21 / passo)
    for q, v, g in zip(p[bons], direcao[bons], grad):
        m = np.argmax(g)
        if m <= 3 or m >= 83 or g[m] < 18:
            continue
        u = q[m, :2] + v[m] * pico(g, m) * passo
        delta = (cam[0][:2] - u) / (cam[0][2] - z)
        yield *u, *delta


def coletar(cams):
    obs = {r: [] for r in [*CAIXAS, *CIRCULOS]}
    for k, img in fotos():
        if k not in cams:
            continue
        cam = cams[k]
        if img is None or img.shape[:2] != tuple(cam[-2:][::-1]):
            raise ValueError(f"Verificar dimensões e orientação de {k}")
        for r, conjunto in obs.items():
            metodo = bordas if r in CAIXAS else radiais
            conjunto.extend((k, *v) for v in metodo(cam, img, r))
    return obs


def resolver(res, init, lim, escala):
    x = least_squares(res, init, loss="soft_l1", f_scale=escala).x
    ok = np.abs(res(x)) < lim
    ajuste = least_squares(lambda q: res(q)[ok], x, loss="soft_l1", f_scale=min(0.09, escala))
    d = res(ajuste.x)
    if not ajuste.success or np.linalg.matrix_rank(ajuste.jac) < len(init):
        raise ValueError("A amostra não determina a geometria.")
    return ajuste.x, d, np.abs(d) < lim


def ajustar(r, t):
    if r in CIRCULOS:
        a, b, z, raio, _dr = CIRCULOS[r]
        v = np.array([q[1:] for q in t])

        def distancia(p):
            x, y, dz, rd = p
            return np.linalg.norm(v[:, :2] + v[:, 2:4] * dz - [x, y], axis=1) - rd

        (x, y, dz, rd), d, ok = resolver(distancia, [a, b, 0, raio], 0.36, 0.085)
        geom = [x, y, z + dz, rd * 2, rd * 2]
    else:
        a, b, z, w, h, *_ = CAIXAS[r]
        init = [a - w / 2, a + w / 2, b - h / 2, b + h / 2, 0]
        s = np.array([[int(i == j) for j in range(4)] + [-f] for k, i, u, f in t])
        valor = np.array([q[2] for q in t])
        if r in ALTURAS:
            dz = ALTURAS[r] - z
            indices = np.flatnonzero(s[:, :4].sum(axis=0))
            # Uma borda de PQ16 está coberta pela cola. A largura nominal fecha a caixa nesse caso.
            x0 = np.array(init[:4])
            ajuste, d, ok = resolver(
                lambda q: s[:, indices] @ q + s[:, 4] * dz - valor, x0[indices], 0.47, 0.095
            )
            x0[indices] = ajuste
            for i in range(4):
                if i not in indices:
                    if i ^ 1 not in indices:
                        raise ValueError("Faltam duas bordas opostas.")
                    x0[i] = x0[i ^ 1] + (-1 if i % 2 == 0 else 1) * [w, h][i // 2]
            x1, x2, y1, y2 = x0
        else:
            (x1, x2, y1, y2, dz), d, ok = resolver(lambda q: s @ q - valor, init, 0.47, 0.095)
        geom = [(x1 + x2) / 2, (y1 + y2) / 2, z + dz, x2 - x1, y2 - y1]
    nt = len({q[0] for q, v in zip(t, ok) if v})
    med, p90 = np.quantile(np.abs(d[ok]), [0.5, 0.9])
    if nt < 4 or min(geom[3:]) <= 0:
        raise ValueError(f"Insuficiência de vistas para {r}")
    return [nt, len(t), int(ok.sum()), *np.round([*geom, med, p90], 4)]


def resumir(obs):
    s = io.StringIO()
    tabela = csv.writer(s, delimiter=";", lineterminator="\n")
    tabela.writerow(
        [
            "alvo",
            "metodo",
            "omitido",
            "vistas",
            "perfis",
            "aceitos",
            "x_mm",
            "y_mm",
            "z_mm",
            "dx_mm",
            "dy_mm",
            "mediana_mm",
            "p90_mm",
        ]
    )
    for r, t in obs.items():
        tipo = (
            "aro_interno"
            if r in ANEL_INTERNO
            else "tampa"
            if r in CIRCULOS
            else "z_imposto"
            if r in ALTURAS
            else "arestas"
        )
        for grupo in ("", "v53", "v54", "v56", "f"):
            v = ajustar(r, [q for q in t if not grupo or not q[0].startswith(grupo)])
            tabela.writerow([r, tipo, grupo or "nenhum", *v])
            if not grupo:
                print(
                    f"{r:10} {v[2]:4}/{v[1]:4} perfis  X {v[3]:5.2f}   Y {v[4]:5.2f}   Z {v[5]:5.2f}   erro mediano {v[8]:.3f} mm"
                )
    return s.getvalue()


def publicar(destino, cams, conferir):
    if destino == AQUI and (len(cams) != 67 or sum(k.startswith("v") for k in cams) != 59):
        raise ValueError("Lote diferente da revisão 10")
    controle = verificar(cams)
    obs = coletar(cams)
    arquivos = {"medidas.csv": resumir(obs), "residuos.json": json.dumps(controle, indent=2) + "\n"}
    for nome, novos in arquivos.items():
        p = destino / nome
        if conferir:
            if p.read_text() != novos:
                raise ValueError(f"Ajustes diferentes da referência em {p}")
        else:
            p.write_text(novos)
    print("Medições conferidas." if conferir else f"Resultados em {destino}")


if __name__ == "__main__":
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--conferir", action="store_true")
    modo.add_argument(
        "--poses", type=Path, help="Avalia outra calibração sem alterar a medição de referência."
    )
    args = parser.parse_args()
    if args.poses:
        destino = LOCAL / args.poses.resolve().parent.name / "comparar"
        destino.mkdir(parents=True, exist_ok=True)
        publicar(destino, poses(args.poses), False)
    else:
        publicar(AQUI, poses(), args.conferir)
