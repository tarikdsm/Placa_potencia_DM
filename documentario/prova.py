"""Compara uma imagem de cada plano com uma renderização independente no mesmo instante."""

from __future__ import annotations

import argparse
import json
import subprocess

import cv2 as cv
import numpy as np
from entrega import AUDIO, yt
from render import Estudio, dirigir, elenco
from texto import FPS, OUT, WORK

TAM = (640, 360)

# Pares de grandezas em que perder a caixa do prefixo mudaria a unidade.
UNIDADES = {
    "pulso": ("60 Hz",),
    "intervalo": ("60 Hz",),
    "ripple": ("68 µF", "101 µF"),
    "joule": ("101 µF",),
    "dreno": ("µH",),
    "picoD": ("25 µH",),
    "coss": ("25 µH",),
    "passo40": ("40 ns",),
    "passo5": ("40 ns", "5 ns"),
    "testeD": ("5 ns",),
    "medir": ("30 mV / 30 mΩ",),
    "limiar": ("75 mV / 30 mΩ",),
    "degrau": ("ms",),
}


def decodificado(mp4, frame):
    # A busca começa entre PTS adjacentes. O primeiro quadro decodificado
    # é o desejado, mesmo quando 1/24 de segundo não cabe em microssegundos.
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "3",
            "-ss",
            f"{max(0, frame - 0.25) / FPS:.8f}",
            "-i",
            mp4,
            "-map",
            "0:v:0",
            "-frames:v",
            "1",
            "-filter_threads",
            "1",
            "-vf",
            f"extractplanes=y,scale={TAM[0]}:{TAM[1]}:flags=area:in_range=full:out_range=full",
            "-c:v",
            "rawvideo",
            "-threads",
            "1",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(data, dtype=np.uint8).reshape(TAM[::-1])


def referencia(g, s, i, lg):
    # Não compartilhar o fundo entre idiomas neste teste.
    im, plano = dirigir(g, s, i, lg, None)
    textos = [caixa[0] for caixa in plano.tela.boxes]
    for unidade in UNIDADES.get(s["key"], ()):
        assert any(unidade in t for t in textos), (s["key"], lg, unidade, textos)
    # Compara luminância BT.709 em faixa limitada. A redução por área
    # suaviza os artefatos de codificação e o arredondamento do rasterizador.
    rgb = cv.resize(im, TAM, interpolation=cv.INTER_AREA)
    matriz = np.array([[0.2126, 0.7152, 0.0722, 0, 0]], dtype=np.float32)
    matriz *= 219 / 255
    matriz[0, 4] = 16
    return cv.transform(rgb, matriz)


def inspecionar(n):
    cv.setNumThreads(1)
    folder = OUT if n == 16 else WORK / "controle"
    g = Estudio()
    dados = []
    for s in elenco():
        if s["ch"] > n:
            continue
        frame = round(0.37 * s["a"] + 0.63 * s["b"])
        teste = {lg: referencia(g, s, frame, lg) for lg in AUDIO}
        for lg, other in zip(AUDIO, AUDIO[::-1], strict=True):
            got = decodificado(folder / yt(lg), frame)
            psnr = cv.PSNR(got, teste[lg])
            cruzado = cv.PSNR(got, teste[other])
            item = {
                "cap": s["ch"],
                "plano": s["key"],
                "quadro": frame,
                "lingua": lg,
                "psnr_y_dB": round(psnr, 3),
                "outro_idioma_dB": round(cruzado, 3),
            }
            dados.append(item)
            if psnr < 35 or cruzado > psnr + 0.1:
                print("Rever", item, flush=True)
        if s["n"] == 1:
            print("Capítulo", s["ch"], flush=True)
    resumo = {
        "planos": len(dados) // 2,
        "amostras": len(dados),
        "luminancia": [*TAM],
        "psnr_y_minimo_dB": min(d["psnr_y_dB"] for d in dados),
        "psnr_y_mediano_dB": round(
            float(np.median([d["psnr_y_dB"] for d in dados])), 3
        ),
        "mais_proximos_do_outro_idioma": sum(
            d["outro_idioma_dB"] > d["psnr_y_dB"] + 0.1 for d in dados
        ),
    }
    (folder if n != 16 else WORK).joinpath("prova.json").write_text(
        json.dumps({"resumo": resumo, "quadros": dados}, ensure_ascii=False, indent=2)
        + "\n"
    )
    print(resumo)
    assert (
        resumo["psnr_y_minimo_dB"] >= 35
        and resumo["mais_proximos_do_outro_idioma"] == 0
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--teste", type=int, choices=range(1, 16), metavar="N")
    inspecionar(parser.parse_args().teste or 16)
