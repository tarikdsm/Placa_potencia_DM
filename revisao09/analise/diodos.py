"""Dimensões aparentes das faces marcadas de D6 e D11 na escala da foto 07."""

import csv
import json
from pathlib import Path

import cv2 as cv
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

DIR = Path(__file__).resolve().parent
RAIZ = DIR.parents[1]
PPM = 50
ORIGEM = np.array([[PPM, 0, -PPM * 22], [0, -PPM, PPM * 32], [0, 0, 1]], dtype=float)
# Anotações manuais na grade de 750 x 500. Não se usam as dimensões do CAD.
# Foto: ((esquerda, direita, topo, base) de D6, idem para D11).
BORDAS = {
    7: ((156, 346, 120, 387), (411, 581, 150, 387)),
    8: ((166, 358, 139, 400), (442, 613, 182, 415)),
    17: ((164, 357, 114, 379), (448, 618, 125, 376)),
    19: ((164, 356, 150, 410), (432, 606, 204, 438)),
    22: ((164, 361, 131, 398), (437, 618, 162, 402)),
    23: ((149, 345, 140, 404), (394, 578, 185, 420)),
}
# Corpos da DIYI e da Good-Ark. Passo típico da Blue Rocket. Usados só no gráfico.
FICHAS = {
    "D6": ("TO-277B", [(3.80, 4.20), (5.30, 5.50), (1.84, 1.84)]),
    "D11": ("SMB", [(3.48, 3.73), (4.25, 4.75), (1.93, 2.08)]),
}


def perfis(cinza):
    im = cv.GaussianBlur(cinza, (0, 0), 1.1)
    return [
        np.abs(cv.Sobel(im, cv.CV_32F, 1, 0, scale=0.125)),
        np.abs(cv.Sobel(im, cv.CV_32F, 0, 1, scale=0.125)).T,
    ]


def refinar(gradiente, inicio, fim, anotacao):
    # Gradiente mediano nos 80% centrais da aresta. Evitar quinas e inscrições.
    recuo = round(0.1 * (fim - inicio))
    perfil = np.median(gradiente[inicio + recuo : fim - recuo, anotacao - 5 : anotacao + 6], axis=0)
    opcoes = [i for i in range(1, 10) if perfil[i] >= 1.5 and perfil[i - 1] < perfil[i] >= perfil[i + 1]]
    if not opcoes:
        return anotacao, False
    pico = min(opcoes, key=lambda i: (abs(i - 5), -perfil[i]))
    return anotacao + pico - 5, True


def medir(perfis_xy, caixa):
    bordas = []
    fontes = []
    for k, p in enumerate(caixa):
        eixo = k // 2
        outra = 2 * (1 - eixo)
        valor, ok = refinar(perfis_xy[eixo], *caixa[outra : outra + 2], p)
        bordas.append(valor)
        fontes.append("G" if ok else "M")
    x0, x1, y0, y1 = bordas
    if not (0 < x0 < x1 < 750 and 0 < y0 < y1 < 500):
        raise ValueError(bordas)
    return bordas, "".join(fontes), [(x1 - x0) / PPM, (y1 - y0) / PPM]


def terminais(cinza):
    # D6: comparar a primeira ilha com translações horizontais de 50 a 140 px.
    esquerdo = cinza[79:113, 178:260]
    busca = cinza[79:113, 178 + 50 : 260 + 140]
    r = cv.matchTemplate(busca, esquerdo, cv.TM_CCOEFF_NORMED)[0]
    deslocamento = 50 + int(r.argmax())
    # D11: seção superior, medindo a zona clara que contém solda e terminal.
    g = cv.Sobel(cv.GaussianBlur(cinza, (0, 0), 1.1), cv.CV_32F, 1, 0, scale=0.125)
    perfil = np.median(g[101:119], axis=0)
    esquerda = 430 + int(perfil[430:515].argmax())
    direita = 515 + int(perfil[515:600].argmin())
    return [(deslocamento, f"{r.max():.3f}", "", ""), (direita - esquerda, "", esquerda, direita)]


def ler():
    with (DIR.parent / "dados/registro.csv").open(encoding="utf-8") as f:
        hs = {
            int(r["foto"]): np.array(json.loads(r["H_pixel_para_mm"]))
            for r in csv.DictReader(f, delimiter=";")
        }
    for foto, caixas in BORDAS.items():
        h = hs[foto]
        uv = cv.perspectiveTransform(np.float64([[[30, 27], [31, 27], [30, 28]]]), np.linalg.inv(h))[0]
        densidade = np.linalg.svd(uv[1:] - uv[0], compute_uv=False).min()
        img = cv.imread(str(RAIZ / f"fotos/originais/{foto:02}.jpg"))
        if img is None:
            raise FileNotFoundError(f"Foto {foto}")
        src = cv.warpPerspective(img, ORIGEM @ h, (750, 500), flags=cv.INTER_CUBIC)
        cinza = cv.cvtColor(src, cv.COLOR_BGR2GRAY)
        grads = perfis(cinza)
        for ref, caixa, terminal in zip(("D6", "D11"), caixas, terminais(cinza), strict=True):
            bordas, fontes, tamanhos = medir(grads, caixa)
            px, correlacao, x0, x1 = terminal
            yield (
                f"{foto:02d}",
                ref,
                f"{densidade:.1f}",
                *bordas,
                fontes,
                px,
                correlacao,
                x0,
                x1,
                *[f"{d:.2f}" for d in (*tamanhos, px / PPM)],
            )


def resumo(linhas):
    medidas = {ref: np.float64([r[-3:] for r in linhas if r[1] == ref]) for ref in FICHAS}
    for ref, val in medidas.items():
        print(
            ref,
            "(L, C, metal) em mm, mínimo, mediana, máximo",
            np.round([val.min(axis=0), np.median(val, axis=0), val.max(axis=0)], 3).tolist(),
        )
        sem_uma = np.array([np.median(np.delete(val, i, axis=0), axis=0) for i in range(len(val))])
        print("Medianas sem uma foto, mín. e máx.", sem_uma.min(axis=0), sem_uma.max(axis=0))
        razao = val[:, 2] / val[:, 0]
        print("Metal/largura", np.round([razao.min(), np.median(razao), razao.max()], 3))
        print(
            "C/L por vista",
            np.round(val[:, 1] / val[:, 0], 3),
            "mediana",
            np.round(np.median(val[:, 1] / val[:, 0]), 3),
        )
    print(
        "L D6 / L D11, C D6 / C D11 por vista",
        np.round(medidas["D6"][:, :2] / medidas["D11"][:, :2], 3).tolist(),
    )
    return medidas


def virgula(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def grafico(medidas):
    tinta = "#142C40"
    claro = "#486174"
    verde = "#00695E"
    figura, eixos = plt.subplots(2, 3, figsize=(14.5, 8.0), dpi=145)
    figura.subplots_adjust(left=0.16, right=0.966, top=0.748, bottom=0.134, wspace=0.205, hspace=0.84)
    figura.text(
        0.041, 0.93, "D6 e D11  |  A geometria vista de seis ângulos", color=tinta, weight="bold", size=22
    )
    figura.text(
        0.042,
        0.878,
        "Cada ponto mostra uma medida aparente em milímetros. As faixas verdes indicam os desenhos de referência.",
        color=claro,
        size=12,
    )
    figura.add_artist(
        plt.Line2D([0.042, 0.967], [0.843, 0.843], transform=figura.transFigure, color="#d3dfe4", lw=1)
    )
    limites = [(3.2, 4.32), (4.1, 5.65), (1.55, 2.24)]
    divisoes = [[3.2, 3.4, 3.6, 3.8, 4, 4.2], [4.2, 4.5, 4.8, 5.1, 5.4], [1.6, 1.75, 1.9, 2.05, 2.2]]
    for i, (ref, (nome, faixas)) in enumerate(FICHAS.items()):
        cor = ["#175B9B", "#AC4A18"][i]
        y = eixos[i, 0].get_position().y1
        figura.text(0.042, y + 0.029, ref, color=cor, size=17, weight="bold")
        figura.text(0.042, y - 0.006, nome, color=claro, size=10, weight="bold")
        for j, (lo, hi) in enumerate(faixas):
            eixo = eixos[i, j]
            v = medidas[ref][:, j]
            titulo = (
                "Largura da face",
                "Comprimento da face",
                "Passo das duas soldas" if i == 0 else "Largura da faixa de solda",
            )[j]
            eixo.text(0, 1.15, titulo, transform=eixo.transAxes, weight="bold", color=tinta, size=12)
            eixo.text(
                1,
                1.15,
                virgula(np.median(v)),
                transform=eixo.transAxes,
                ha="right",
                weight="bold",
                color=cor,
                size=13,
            )
            eixo.set_xlim(*limites[j])
            eixo.set_ylim(len(BORDAS) - 0.45, -0.55)
            eixo.set_yticks(range(len(BORDAS)), [f"Foto {n:02d}" for n in BORDAS] if j == 0 else [])
            eixo.set_xticks(divisoes[j])
            eixo.xaxis.set_major_formatter(FuncFormatter(lambda x, _: virgula(x, 2)))
            eixo.set_facecolor("#F5F8F9")
            if hi > lo:
                eixo.axvspan(lo, hi, color="#C6EBDF", lw=0)
                legenda = f"{virgula(lo)} a {virgula(hi)}"
            else:
                eixo.axvline(lo, color=verde, lw=1.9)
                legenda = f"{virgula(lo)} típico"
            eixo.text(0, 1.024, "Desenho  " + legenda, transform=eixo.transAxes, color=verde, size=9.8)
            eixo.text(1, 1.024, "Mediana", transform=eixo.transAxes, ha="right", color=claro, size=9.8)
            eixo.grid(axis="y", color="white", lw=1.75, zorder=1)
            eixo.scatter(v, np.arange(len(v)), color=cor, s=63, zorder=3, lw=1.1, edgecolors="white")
            eixo.spines[:].set_visible(False)
            eixo.tick_params(length=0, pad=6, labelsize=9.6, colors=claro)
    figura.text(
        0.042,
        0.037,
        "Escala estimada pela placa de 100 × 75 mm. A solda pode alargar o metal visível. As fotos não comprovam os códigos das peças.",
        color=claro,
        size=10.4,
    )
    figura.savefig(DIR / "diodos.png", facecolor="white")
    plt.close(figura)


def principal():
    linhas = list(ler())
    with (DIR / "diodos.csv").open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter=";", lineterminator="\n")
        out.writerow(
            [
                "foto",
                "ref",
                "px_orig_por_mm",
                "esq_px",
                "dir_px",
                "topo_px",
                "base_px",
                "fonte_EDTB",
                "passo_ou_faixa_px",
                "corr_D6",
                "esq_metal_D11_px",
                "dir_metal_D11_px",
                "largura_mm",
                "comprimento_mm",
                "passo_D6_ou_faixa_D11_mm",
            ]
        )
        out.writerows(linhas)
    grafico(resumo(linhas))


if __name__ == "__main__":
    principal()
