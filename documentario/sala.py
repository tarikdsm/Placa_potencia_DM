"""Empacota o reprodutor local com as transcrições e os capítulos, sem os vídeos."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from base64 import b64encode

from entrega import PLANO, capitulos, srt, yt
from texto import BASE, FPS, LANG, OUT, ROOT, WORK

NOME = "UDR_Assistir.html"
FOTOGRAMAS = (
    "explodir",
    "nuvem",
    "via",
    "choke",
    "parA",
    "mos",
    "n3",
    "folha",
    "dreno",
    "marcaD",
    "luz",
    "trio",
    "areas",
    "r060",
    "cai22",
    "juntar",
)


def b64(path):
    return b64encode(path.read_bytes()).decode("ascii")


def tempo(t):
    h, m, s, ms = map(int, re.split("[:,]", t))
    return h * 3600 + m * 60 + s + ms / 1000


def falas(lg):
    rows = []
    for bloco in srt(lg).read_text(encoding="utf-8").strip().split("\n\n"):
        _, times, *text = bloco.splitlines()
        a, b = times.split(" --> ")
        rows.append([tempo(a), tempo(b), "\n".join(text)])
    assert len(rows) == 2 * len(PLANO)
    return rows


def amostra(key, teste):
    p = next(s for s in PLANO if s["key"] == key)
    a = p["a"]
    pos = (a + 0.64 * (p["b"] - a)) / FPS
    if teste:
        # Permite testar a interface enquanto o filme completo ainda renderiza.
        fotos = list((WORK / "previas").glob(f"??_??_{key}_*.jpg"))
        file = (
            min(fotos, key=lambda x: abs(int(x.stem.split("_")[-1]) - 64))
            if fotos
            else BASE / "capa.jpg"
        )
        args = ["-i", file]
    else:
        args = ["-ss", f"{pos:.5f}", "-i", OUT / yt("pt-BR")]
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-threads",
            "2",
            *args,
            "-filter_threads",
            "1",
            "-vf",
            "scale=256:144:flags=lanczos",
            "-frames:v",
            "1",
            "-c:v",
            "mjpeg",
            "-q:v",
            "4",
            "-f",
            "image2pipe",
            "-",
        ]
    )
    assert data[:2] == bytes.fromhex("ffd8")
    return b64encode(data).decode("ascii")


def montar(teste=False):
    destino = WORK / "controle" if teste else OUT
    destino.mkdir(exist_ok=True, parents=True)
    fontes = ROOT / "visualizador/vendor"
    conteudo = {
        "videos": {lg: yt(lg) for lg in LANG[:2]},
        "falas": {lg: falas(lg) for lg in LANG},
        "capitulos": [
            [a / FPS, t, amostra(key, teste)]
            for (a, _, t), key in zip(capitulos(), FOTOGRAMAS, strict=True)
        ],
    }
    pacote = {
        "DADOS": json.dumps(
            conteudo, ensure_ascii=False, separators=(",", ":")
        ).replace("<", r"\u003c"),
        "POSTER": b64(BASE / "capa.jpg"),
        "FONTE": b64(fontes / "manrope.woff2"),
        "LICENCA": (fontes / "LICENSE-manrope.txt").read_text(),
    }
    html = (BASE / "sala.html").read_text(encoding="utf-8")
    for item, t in pacote.items():
        tag = "{{" + item + "}}"
        assert html.count(tag) == 1, item
        html = html.replace(tag, t)
    (destino / NOME).write_text(html, encoding="utf-8")
    print(
        NOME,
        "·",
        len(conteudo["capitulos"]),
        "capítulos ·",
        len(conteudo["falas"]),
        "idiomas",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--teste", action="store_true")
    montar(p.parse_args().teste)
