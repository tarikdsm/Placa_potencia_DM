"""Quadros do filme. Prévia com --teste 01 02, saída final por capítulos."""

import argparse
import os
import subprocess
import time
from importlib import import_module

from arte import Tela
from motor import WORK, Filme3D, mix
from PIL import Image
from planos import CAPS, FILME, FPS, Plano, legenda

PASTA = WORK / "quadros"
PREV = WORK / "prev"


def diretor(g, frame, sub=False):
    f = Plano(g, frame)
    modulo = [
        "entrada",
        "entrada",
        "entrada",
        "entrada",
        "primario",
        "primario",
        "primario",
        "primario",
        "controle",
        "controle",
        "controle",
        "controle",
        "controle",
    ][f.cap - 1]
    getattr(import_module(modulo), "cap" + str(f.cap))(f)
    im = f.end(sub)
    return im, f


def codifica(saida, w, h, crf=15.5, perfil="medium"):
    return subprocess.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-video_size",
            f"{w}x{h}",
            "-framerate",
            str(FPS),
            "-i",
            "-",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-an",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.1",
            "-threads",
            "6",
            "-preset",
            perfil,
            "-crf",
            str(crf),
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_range",
            "tv",
            "-g",
            "72",
            "-video_track_timescale",
            "24000",
            str(saida),
        ],
        stdin=subprocess.PIPE,
        bufsize=-1,
    )


def finalizar(g, num, cc, forcar, duplo=False):
    jobs = []
    for sub in [False, True] if duplo else [cc]:
        saida = PASTA / (f"{num:02d}" + ("_cc" if sub else "") + ".mp4")
        temp = saida.with_suffix(".temp.mp4")
        if saida.exists() and not forcar:
            print("Pronto", saida, flush=True)
            continue
        jobs.append((codifica(temp, g.w, g.h), saida, temp, sub))
    if not jobs:
        return
    ini = CAPS[num][0]["inicio"]
    end = CAPS[num][-1]["fim"]
    start = time.perf_counter()
    try:
        for i in range(ini, end):
            im, f = diretor(g, i, False)
            for p, saida, temp, sub in jobs:
                if sub:
                    s = Tela(im)
                    legenda(s, f.t)
                    s.finish()
                p.stdin.write(im.data)
            if i % 192 == 191 or i + 1 == end:
                elap = time.perf_counter() - start
                print(
                    f"{f.ref}   {i - ini + 1:4}/{end - ini:4}   {elap:.1f} s  {(i - ini + 1) / elap:4.1f} fps",
                    flush=True,
                )
    finally:
        for p, _, _, _ in jobs:
            p.stdin.close()
        for p, _, _, _ in jobs:
            assert p.wait() == 0
    for p, saida, temp, sub in jobs:
        probe = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(temp)]
        )
        assert int(probe.strip()) == end - ini
        os.replace(temp, saida)
        print("Salvo", saida, flush=True)


def revisar(f):
    avisos = []
    for i, (s, x, y, x2, y2, sz, a) in enumerate(f.tela.boxes):
        if a < 0.44:
            continue
        if x < -3 or x2 > 1923 or y < -4 or y2 > 1083 or (y2 > 897 and y < 892):
            avisos.append(("margem", s, round(x), round(x2), round(y), round(y2)))
        if sz < 18:
            avisos.append(("tamanho", s, round(sz)))
        for t, u, v, u2, v2, zz, b in f.tela.boxes[:i]:
            if b < 0.44 or t == s:
                continue
            area = max(0, min(x2, u2) - max(x, u)) * max(0, min(y2, v2) - max(y, v))
            if area > min((x2 - x) * (y2 - y), (u2 - u) * (v2 - v)) * 0.087:
                avisos.append(("cruzamento", s, t))
    if avisos:
        print(f.ref, f.frame, avisos, flush=True)


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("cap", nargs="*", help="capítulos (01) ou tomadas (01-04)")
    arg.add_argument("--teste", action="store_true", help="comparar quadros com legenda")
    arg.add_argument("--tempos", default=".61", help="frações da tomada, separadas por vírgula")
    arg.add_argument("--largura", type=int, default=960)
    arg.add_argument("--cc", action="store_true", help="gravar legenda no quadro")
    arg.add_argument("--sem-cc", action="store_true", help="teste sem legenda")
    arg.add_argument("--duplo", action="store_true", help="versão limpa e versão com legendas fixas")
    arg.add_argument("--forcar", action="store_true")
    arg.add_argument("--rapido", action="store_true")
    args = arg.parse_args()
    PASTA.mkdir(exist_ok=True)
    PREV.mkdir(exist_ok=True)
    w = args.largura if args.teste else 1920
    g = Filme3D(
        w, w * 9 // 16, 0 if (args.teste and args.rapido) else 4, 1280 if args.teste and w < 1600 else 2304
    )
    if args.teste:
        for shot in FILME:
            if args.cap and not any(
                str(shot["cap"]) == k.lstrip("0") or shot["id"] == k or shot["cena"] == k for k in args.cap
            ):
                continue
            for at in map(float, args.tempos.split(",")):
                t = min(shot["fim"] - 1, round(mix(shot["inicio"], shot["fim"], at)))
                im, f = diretor(g, t, not args.sem_cc)
                revisar(f)
                Image.fromarray(im).convert("RGB").save(
                    PREV / f"{f.ref}_{round(at * 100):02d}.jpg", quality=96, subsampling=0
                )
    else:
        for i in list(map(int, args.cap)) or list(CAPS):
            finalizar(g, i, args.cc, args.forcar, args.duplo)


if __name__ == "__main__":
    main()
