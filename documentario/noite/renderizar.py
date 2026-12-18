"""Exporta o master 9:16 em AVC e as folhas de conferência da nova animação."""

import argparse
import json
import subprocess

from base import FPS, TMP, TOTAL
from graficos import render
from palco_noite import Noite
from PIL import Image


def ensaio(w=540):
    g = Noite(w)
    momentos = [
        0,
        0.69,
        2.54,
        4.32,
        6.26,
        7.37,
        9.0,
        9.71,
        11.9,
        12.56,
        13.7,
        15.62,
        18.2,
        20.79,
        22.97,
        24.86,
        26.34,
        29.24,
        31.35,
        32.4,
        33.54,
        34.98,
        36.57,
        37.95,
        39.98,
        41.5,
        43.44,
        45.17,
        47.64,
        49.36,
    ]
    salida = Image.new("RGB", (222 * 5, 395 * 6))
    for i, t in enumerate(momentos):
        pic, _boxes = render(g, t)
        im = Image.fromarray(pic).convert("RGB")
        im.save(TMP / f"q{i:02d}.png")
        salida.paste(
            im.resize((222, 395), Image.Resampling.LANCZOS), (i % 5 * 222, i // 5 * 395)
        )
    salida.save(TMP / "serie.jpg", quality=94, subsampling=0)


def filme():
    g = Noite(1080)
    flags = [
        "ffmpeg",
        "-nostdin",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-r",
        str(FPS),
        "-s",
        "1080x1920",
        "-i",
        "pipe:0",
        "-map_metadata",
        "-1",
        "-an",
        "-filter_threads",
        "3",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-preset",
        "medium",
        "-crf",
        "14.7",
        "-g",
        str(2 * FPS),
        "-threads",
        "8",
        "-bf",
        "2",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_range",
        "tv",
        "-movflags",
        "+faststart",
        TMP / "imagem.tmp.mp4",
    ]
    proc = subprocess.Popen(flags, stdin=subprocess.PIPE)
    alertas = []
    try:
        for i in range(TOTAL):
            pic, boxes = render(g, i / FPS)
            for s, x, y, x2, y2, sz, a in boxes:
                if a > 0.20 and (x < 28 or x2 > 984 or y < 82 or y2 > 1435 or sz < 26):
                    alertas.append(
                        (i, s, *[round(float(w), 1) for w in (x, y, x2, y2, sz, a)])
                    )
            proc.stdin.write(pic.data)
            if (i + 1) % 60 == 0:
                print(f"{i + 1}/{TOTAL}", flush=True)
    finally:
        proc.stdin.close()
        assert proc.wait() == 0
    (TMP / "imagem.tmp.mp4").replace(TMP / "imagem.mp4")
    (TMP / "tipos.json").write_text(json.dumps(alertas, indent=1, ensure_ascii=False))
    print(len(alertas), "alertas de margem e legibilidade")


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--ensaio", action="store_true")
    arg.add_argument("--largura", type=int, default=540)
    args = arg.parse_args()
    if args.ensaio:
        ensaio(args.largura)
    else:
        filme()
