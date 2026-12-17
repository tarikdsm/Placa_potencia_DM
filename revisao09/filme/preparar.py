"""Prepara arquivos locais para as tomadas. Não altera as fotos nem os filmes originais."""

import csv
import json
import subprocess
from pathlib import Path

import cv2 as cv
import numpy as np
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image, ImageOps

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
WORK = ROOT / ".local/r09/filme"
WORK.mkdir(parents=True, exist_ok=True)
FILES = ROOT / "fotos/originais"


def fontes():
    for i in [500, 600, 700, 800]:
        a = TTFont(ROOT / "visualizador/vendor/manrope.woff2")
        instantiateVariableFont(a, {"wght": i}, inplace=True)
        a.flavor = None
        a.save(WORK / f"m{i}.ttf")
    a = TTFont(ROOT / "visualizador/vendor/plex.woff2")
    a.flavor = None
    a.save(WORK / "mono.ttf")


def videos():
    for name in ("53", "54", "56", "wa"):
        temp = WORK / name
        temp.mkdir(exist_ok=True)
        src = (
            ROOT / "fotos/filmagens" / f"IMG_95{name}.mov" if name != "wa" else FILES / "WhatsApp_170105.mp4"
        )
        if (temp / "pronto").exists() and (temp / "pronto").stat().st_mtime > src.stat().st_mtime:
            continue
        fx = "fps=24"
        if name != "wa":
            fx += ",zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
        args = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-threads",
            "5",
            "-i",
            str(src),
            "-an",
            "-map_metadata",
            "-1",
            "-vf",
            fx,
            "-pix_fmt",
            "yuvj444p",
            "-q:v",
            "2",
            "-start_number",
            "0",
            "-threads",
            "4",
            str(temp / "%04d.jpg"),
        ]
        subprocess.run(args, check=True)
        files = list(temp.glob("*.jpg"))
        assert len(files) > 285
        print(name, len(files), flush=True)
        (temp / "pronto").write_text(str(len(files)))


def fotos():
    dest = WORK / "fotos"
    dest.mkdir(exist_ok=True)
    fontes = {f"{i:02d}": FILES / f"{i:02d}.jpg" for i in range(1, 24)}
    with (FILES.parent / "microscopia.csv").open(encoding="utf-8-sig") as f:
        for registro in csv.DictReader(f, delimiter=";"):
            fontes[registro["id"]] = FILES / "Dino-lite" / registro["arquivo"]
    for nome, f in fontes.items():
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        im.thumbnail((3500, 3500), Image.Resampling.LANCZOS)
        im.save(dest / (nome + ".jpg"), quality=96, subsampling=0)
    with (BASE.parent / "dados/registro.csv").open() as f:
        for d in csv.DictReader(f, delimiter=";"):
            if int(d["foto"]) not in (7, 8, 9, 16, 18, 19, 21, 22, 23):
                continue
            nome = f"{int(d['foto']):02d}"
            h = np.float64(json.loads(d["H_pixel_para_mm"]))
            src = cv.imread(str(FILES / (nome + ".jpg")))
            scale = np.array([[36.0, 0, 0], [0, -36.0, 2700], [0, 0, 1]])
            im = cv.warpPerspective(src, scale @ h, (3600, 2700), flags=cv.INTER_CUBIC)
            cv.imwrite(str(dest / ("b" + nome + ".jpg")), im, [cv.IMWRITE_JPEG_QUALITY, 97])


if __name__ == "__main__":
    fontes()
    fotos()
    videos()
